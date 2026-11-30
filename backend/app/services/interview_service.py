"""
GenAI Interview Preparation Studio Service.
Provides question generation, answer evaluation, and final performance reporting.
Uses Gemini/OpenAI when available, with a comprehensive heuristic question bank and rubric fallback.
"""
import json
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.resume import Resume, ResumeExtractedData
from app.models.interview import (
    InterviewSession,
    InterviewQuestion,
    InterviewAnswer,
    InterviewEvaluation,
    InterviewReport,
)

logger = logging.getLogger(__name__)

def _is_valid_key(key: Optional[str]) -> bool:
    if not key:
        return False
    k = key.lower().strip()
    return not (k.startswith("your_") or "placeholder" in k or k == "")

# Domain-specific question bank for fallback or demo modes
QUESTION_BANK: Dict[str, List[Dict[str, Any]]] = {
    "python": [
        {"q": "Explain how Python handles memory management and the role of the GIL.", "category": "Python", "difficulty": "medium"},
        {"q": "What is the difference between deepcopy and shallow copy in Python? Provide an example.", "category": "Python", "difficulty": "easy"},
        {"q": "How do Python decorators work under the hood? Explain with an example of a timing decorator.", "category": "Python", "difficulty": "medium"},
        {"q": "Explain generators and iterators in Python. When would you use a generator over a list comprehension?", "category": "Python", "difficulty": "medium"},
        {"q": "How does FastAPI achieve high performance with async/await compared to traditional WSGI frameworks?", "category": "Python", "difficulty": "hard"},
    ],
    "sql": [
        {"q": "Explain the difference between WHERE and HAVING clauses in SQL with an example.", "category": "SQL", "difficulty": "easy"},
        {"q": "What are database indexes, how do B-Tree indexes work, and when can an index degrade query performance?", "category": "SQL", "difficulty": "medium"},
        {"q": "Explain ACID properties in relational databases and how isolation levels impact concurrency.", "category": "SQL", "difficulty": "hard"},
        {"q": "What is database normalization? Explain 1NF, 2NF, and 3NF with examples.", "category": "SQL", "difficulty": "medium"},
        {"q": "Explain the difference between INNER JOIN, LEFT JOIN, and FULL OUTER JOIN with edge cases.", "category": "SQL", "difficulty": "easy"},
    ],
    "java": [
        {"q": "Explain the difference between JVM, JRE, and JDK in Java.", "category": "Java", "difficulty": "easy"},
        {"q": "How does Garbage Collection work in Java, and what are the generational GC spaces?", "category": "Java", "difficulty": "hard"},
        {"q": "Explain the difference between String, StringBuilder, and StringBuffer in Java.", "category": "Java", "difficulty": "medium"},
        {"q": "What is the contract between equals() and hashCode() in Java, and why is it important in HashMaps?", "category": "Java", "difficulty": "medium"},
    ],
    "dsa": [
        {"q": "Explain the time and space complexity of QuickSort vs MergeSort. When would you prefer one over the other?", "category": "DSA", "difficulty": "medium"},
        {"q": "How would you detect a cycle in a linked list in O(n) time and O(1) space?", "category": "DSA", "difficulty": "medium"},
        {"q": "Explain how a Hash Table handles collisions using Chaining vs Open Addressing.", "category": "DSA", "difficulty": "medium"},
        {"q": "What is Dynamic Programming? Explain the difference between Memoization (Top-Down) and Tabulation (Bottom-Up).", "category": "DSA", "difficulty": "hard"},
    ],
    "ml": [
        {"q": "Explain the bias-variance tradeoff and how regularization (L1/L2) mitigates overfitting.", "category": "ML", "difficulty": "medium"},
        {"q": "What is the difference between Precision, Recall, and F1-Score? When is Recall more critical than Precision?", "category": "ML", "difficulty": "easy"},
        {"q": "Explain how the self-attention mechanism works in Transformer architectures.", "category": "GenAI", "difficulty": "hard"},
        {"q": "What is Retrieval-Augmented Generation (RAG) and how does it prevent LLM hallucination?", "category": "GenAI", "difficulty": "medium"},
    ],
    "hr": [
        {"q": "Tell me about a challenging technical project you worked on. How did you overcome obstacles?", "category": "Behavioral", "difficulty": "easy"},
        {"q": "Describe a situation where you had a disagreement with a team member on technical architecture. How did you resolve it?", "category": "Behavioral", "difficulty": "medium"},
        {"q": "Where do you see yourself in 3 years, and how does this role align with your career goals?", "category": "HR", "difficulty": "easy"},
        {"q": "How do you handle tight deadlines and shifting priorities when developing software?", "category": "Behavioral", "difficulty": "medium"},
    ]
}

def generate_questions_for_session(
    target_role: str,
    interview_type: str,
    difficulty: str,
    total_questions: int,
    candidate_skills: List[str],
) -> List[Dict[str, Any]]:
    """Generate tailored questions using LLM or structured domain question bank."""
    questions: List[Dict[str, Any]] = []

    # Attempt Gemini generation if key is present
    if _is_valid_key(settings.GEMINI_API_KEY):
        try:
            import google.generativeai as genai
            genai.configure(api_key=settings.GEMINI_API_KEY)
            model = genai.GenerativeModel("gemini-1.5-flash")
            prompt = f"""
You are an expert technical interviewer conducting a {interview_type} interview for a {target_role} position.
Candidate skills: {', '.join(candidate_skills[:10]) if candidate_skills else 'Standard industry skills'}.
Target difficulty: {difficulty}.
Generate exactly {total_questions} interview questions.

Return ONLY a valid JSON list of objects:
[
  {{"question_number": 1, "question_text": "...", "category": "Technical", "difficulty": "{difficulty}"}}
]
"""
            res = model.generate_content(prompt)
            raw = res.text.strip()
            if raw.startswith("```"):
                lines = raw.splitlines()
                if lines[0].startswith("```"): lines = lines[1:]
                if lines and lines[-1].startswith("```"): lines = lines[:-1]
                raw = "\n".join(lines).strip()
            parsed = json.loads(raw)
            if isinstance(parsed, list) and len(parsed) >= 1:
                return parsed[:total_questions]
        except Exception as e:
            logger.warning("Gemini question generation failed: %s; falling back to question bank", e)

    # Heuristic Question Bank Selection
    pool: List[Dict[str, Any]] = []
    if interview_type == "hr":
        pool = QUESTION_BANK["hr"]
    elif interview_type in ["technical", "coding"]:
        # Match questions to candidate skills or role keywords
        role_lower = target_role.lower()
        if "python" in role_lower or any("python" in s.lower() for s in candidate_skills):
            pool.extend(QUESTION_BANK["python"])
        if "data" in role_lower or "sql" in role_lower or any("sql" in s.lower() for s in candidate_skills):
            pool.extend(QUESTION_BANK["sql"])
        if "ml" in role_lower or "ai" in role_lower or any("ai" in s.lower() or "ml" in s.lower() for s in candidate_skills):
            pool.extend(QUESTION_BANK["ml"])
        if "java" in role_lower:
            pool.extend(QUESTION_BANK["java"])
        pool.extend(QUESTION_BANK["dsa"])
    else:  # Mixed
        pool = QUESTION_BANK["python"][:2] + QUESTION_BANK["sql"][:2] + QUESTION_BANK["hr"][:2] + QUESTION_BANK["dsa"][:2]

    if not pool:
        pool = QUESTION_BANK["python"] + QUESTION_BANK["dsa"]

    # Select total_questions cycling if needed
    for idx in range(total_questions):
        item = pool[idx % len(pool)]
        questions.append({
            "question_number": idx + 1,
            "question_text": item["q"],
            "category": item["category"],
            "difficulty": item["difficulty"],
        })

    return questions

def evaluate_candidate_answer(
    question_text: str,
    answer_text: str,
    target_role: str,
    difficulty: str,
) -> Dict[str, Any]:
    """Evaluate candidate answer using LLM or structured NLP rubrics."""
    if _is_valid_key(settings.GEMINI_API_KEY):
        try:
            import google.generativeai as genai
            genai.configure(api_key=settings.GEMINI_API_KEY)
            model = genai.GenerativeModel("gemini-1.5-flash")
            prompt = f"""
Evaluate the candidate's answer for the following technical interview question:
ROLE: {target_role}
DIFFICULTY: {difficulty}
QUESTION: {question_text}
CANDIDATE ANSWER: {answer_text}

Score the answer strictly and fairly. Return ONLY a valid JSON object:
{{
  "relevance_score": 0.85,
  "accuracy_score": 0.80,
  "completeness_score": 0.75,
  "covered_concepts": ["concept1", "concept2"],
  "missing_concepts": ["missing1"],
  "strengths": ["Clear explanation of X"],
  "weaknesses": ["Could mention edge case Y"],
  "suggestions": "Include concrete code example or time complexity.",
  "sample_answer": "A comprehensive ideal response..."
}}
"""
            res = model.generate_content(prompt)
            raw = res.text.strip()
            if raw.startswith("```"):
                lines = raw.splitlines()
                if lines[0].startswith("```"): lines = lines[1:]
                if lines and lines[-1].startswith("```"): lines = lines[:-1]
                raw = "\n".join(lines).strip()
            return json.loads(raw)
        except Exception as e:
            logger.warning("Gemini evaluation failed: %s; using rubric evaluator", e)

    # Heuristic NLP Rubric Evaluation
    ans_len = len(answer_text.strip().split())
    # Length & substance heuristics
    if ans_len < 10:
        rel, acc, comp = 0.40, 0.35, 0.30
        strengths = ["Answer provided"]
        weaknesses = ["Answer is very brief; lacks depth, explanation, and concrete examples"]
        suggestions = "Expand on your reasoning. Define key terms and explain how they operate in practice."
    elif ans_len < 35:
        rel, acc, comp = 0.70, 0.65, 0.60
        strengths = ["Direct response to the question", "Basic conceptual familiarity"]
        weaknesses = ["Lacks discussion of trade-offs, edge cases, or performance implications"]
        suggestions = "Mention practical use cases, time/space complexities, or real-world trade-offs."
    else:
        rel, acc, comp = 0.88, 0.85, 0.82
        strengths = ["Detailed and structured response", "Good technical vocabulary and depth"]
        weaknesses = ["Could include a concise code snippet or architectural diagram reference"]
        suggestions = "Structure your answer using the STAR (Situation, Task, Action, Result) method for behavioral or problem-solving questions."

    return {
        "relevance_score": rel,
        "accuracy_score": acc,
        "completeness_score": comp,
        "covered_concepts": ["Core Definition", "Working Mechanism"],
        "missing_concepts": ["Edge Cases", "Scalability Considerations"],
        "strengths": strengths,
        "weaknesses": weaknesses,
        "suggestions": suggestions,
        "sample_answer": f"In an ideal interview answer for '{question_text}', start by clearly defining the concept, outline key components, contrast with alternatives, and discuss performance/trade-offs in production.",
    }
