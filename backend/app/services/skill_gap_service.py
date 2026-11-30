"""
Skill Gap Analysis Service.

Compares user's resume skills against role requirements (via Gemini LLM or
hardcoded fallback) and persists results to skill_gap_analyses /
learning_roadmaps / roadmap_items tables.
"""
import json
import logging
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.resume import Resume, ResumeExtractedData
from app.models.skill_gap import LearningRoadmap, RoadmapItem, SkillGapAnalysis

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Hardcoded role → skills fallback dict
# ---------------------------------------------------------------------------
ROLE_SKILLS: Dict[str, List[str]] = {
    "full-stack engineer": ["React", "Node.js", "Python", "SQL", "REST API", "Git", "Docker", "TypeScript"],
    "ml engineer": ["Python", "PyTorch", "TensorFlow", "Scikit-learn", "NLP", "MLOps", "Docker", "SQL"],
    "ai engineer": ["Python", "LangChain", "Gemini API", "OpenAI API", "FastAPI", "Docker", "Vector DB", "Prompt Engineering"],
    "backend engineer": ["Python", "FastAPI", "SQL", "PostgreSQL", "Redis", "Docker", "REST API", "JWT"],
    "frontend engineer": ["React", "TypeScript", "Tailwind CSS", "Vite", "REST API", "Git", "Testing"],
    "data scientist": ["Python", "Pandas", "NumPy", "Matplotlib", "Scikit-learn", "SQL", "Statistics"],
    "devops engineer": ["Docker", "Kubernetes", "CI/CD", "Linux", "Terraform", "AWS", "Git"],
    "software engineer": ["Python", "JavaScript", "SQL", "Git", "REST API", "Testing", "Docker"],
}

_DEFAULT_FALLBACK_ROLE = "software engineer"

# ---------------------------------------------------------------------------
# Learning resources per skill (heuristic)
# ---------------------------------------------------------------------------
_SKILL_RESOURCES: Dict[str, List[str]] = {
    "React": ["https://react.dev/learn", "https://www.freecodecamp.org/learn/front-end-development-libraries/"],
    "Node.js": ["https://nodejs.org/en/learn/getting-started/introduction-to-nodejs", "https://www.theodinproject.com/paths/full-stack-javascript"],
    "Python": ["https://docs.python.org/3/tutorial/", "https://realpython.com/"],
    "SQL": ["https://sqlbolt.com/", "https://www.w3schools.com/sql/"],
    "REST API": ["https://restfulapi.net/", "https://developer.mozilla.org/en-US/docs/Learn/JavaScript/Client-side_web_APIs/Introduction"],
    "Git": ["https://git-scm.com/book/en/v2", "https://learngitbranching.js.org/"],
    "Docker": ["https://docs.docker.com/get-started/", "https://www.youtube.com/watch?v=fqMOX6JJhGo"],
    "TypeScript": ["https://www.typescriptlang.org/docs/handbook/", "https://www.totaltypescript.com/tutorials"],
    "PyTorch": ["https://pytorch.org/tutorials/", "https://www.fast.ai/"],
    "TensorFlow": ["https://www.tensorflow.org/tutorials", "https://developers.google.com/machine-learning/crash-course"],
    "Scikit-learn": ["https://scikit-learn.org/stable/tutorial/", "https://www.kaggle.com/learn/intro-to-machine-learning"],
    "NLP": ["https://www.nltk.org/book/", "https://huggingface.co/learn/nlp-course/"],
    "MLOps": ["https://ml-ops.org/", "https://www.coursera.org/specializations/machine-learning-engineering-for-production-mlops"],
    "LangChain": ["https://python.langchain.com/docs/get_started/introduction", "https://www.deeplearning.ai/short-courses/langchain-for-llm-application-development/"],
    "Gemini API": ["https://ai.google.dev/gemini-api/docs", "https://www.cloudskillsboost.google/"],
    "OpenAI API": ["https://platform.openai.com/docs/quickstart", "https://www.deeplearning.ai/short-courses/chatgpt-prompt-engineering-for-developers/"],
    "FastAPI": ["https://fastapi.tiangolo.com/tutorial/", "https://realpython.com/fastapi-python-web-apis/"],
    "Vector DB": ["https://www.pinecone.io/learn/vector-database/", "https://qdrant.tech/documentation/"],
    "Prompt Engineering": ["https://www.promptingguide.ai/", "https://www.deeplearning.ai/short-courses/chatgpt-prompt-engineering-for-developers/"],
    "PostgreSQL": ["https://www.postgresql.org/docs/current/tutorial.html", "https://www.postgresqltutorial.com/"],
    "Redis": ["https://redis.io/learn", "https://realpython.com/python-redis/"],
    "JWT": ["https://jwt.io/introduction/", "https://auth0.com/learn/json-web-tokens/"],
    "Tailwind CSS": ["https://tailwindcss.com/docs/installation", "https://www.youtube.com/watch?v=pfaSUYaSgRo"],
    "Vite": ["https://vitejs.dev/guide/", "https://www.youtube.com/watch?v=89NJdbYTgJ8"],
    "Testing": ["https://docs.pytest.org/en/stable/getting-started.html", "https://testingjavascript.com/"],
    "Pandas": ["https://pandas.pydata.org/docs/getting_started/", "https://www.kaggle.com/learn/pandas"],
    "NumPy": ["https://numpy.org/learn/", "https://www.w3schools.com/python/numpy/"],
    "Matplotlib": ["https://matplotlib.org/stable/tutorials/", "https://www.datacamp.com/courses/introduction-to-matplotlib"],
    "Statistics": ["https://www.khanacademy.org/math/statistics-probability", "https://www.coursera.org/learn/statistics-for-data-science-python"],
    "Kubernetes": ["https://kubernetes.io/docs/tutorials/", "https://www.coursera.org/learn/google-kubernetes-engine"],
    "CI/CD": ["https://www.atlassian.com/continuous-delivery/ci-vs-ci-vs-cd", "https://docs.github.com/en/actions/learn-github-actions"],
    "Linux": ["https://linuxjourney.com/", "https://overthewire.org/wargames/bandit/"],
    "Terraform": ["https://developer.hashicorp.com/terraform/tutorials", "https://www.udemy.com/course/terraform-beginner-to-advanced/"],
    "AWS": ["https://aws.amazon.com/training/", "https://www.freecodecamp.org/news/pass-the-aws-developer-associate-exam-with-this-free-16-hour-course/"],
    "JavaScript": ["https://javascript.info/", "https://developer.mozilla.org/en-US/docs/Learn/JavaScript"],
}

_DEFAULT_RESOURCES = ["https://www.google.com/search?q=learn+{skill}", "https://www.youtube.com/results?search_query=learn+{skill}"]


def _get_resources_for_skill(skill: str) -> List[str]:
    return _SKILL_RESOURCES.get(skill, [r.format(skill=skill.replace(" ", "+")) for r in _DEFAULT_RESOURCES])


def _priority_for_index(idx: int, total: int) -> str:
    """Assign priority based on position in missing skills list."""
    if total == 0:
        return "medium"
    pct = idx / total
    if pct < 0.33:
        return "high"
    if pct < 0.67:
        return "medium"
    return "low"


# ---------------------------------------------------------------------------
# Gemini helper
# ---------------------------------------------------------------------------
def _is_valid_key(key: Optional[str]) -> bool:
    if not key:
        return False
    k = key.lower().strip()
    return not (k.startswith("your_") or "placeholder" in k or k == "")


def _get_role_skills_via_gemini(target_role: str) -> Optional[List[str]]:
    """Ask Gemini for a list of skills required for target_role.

    Returns list of skill strings, or None on failure / missing key.
    """
    if not _is_valid_key(settings.GEMINI_API_KEY):
        return None
    try:
        import google.generativeai as genai  # type: ignore
        genai.configure(api_key=settings.GEMINI_API_KEY)
        model = genai.GenerativeModel("gemini-1.5-flash")
        prompt = (
            f"List the top technical skills required for a '{target_role}' position. "
            "Return ONLY a JSON array of skill name strings, no explanation, no markdown, "
            "no extra text. Example: [\"Python\", \"Docker\", \"SQL\"]"
        )
        response = model.generate_content(prompt)
        raw = response.text.strip()
        # Strip possible markdown code fences
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        skills = json.loads(raw)
        if isinstance(skills, list) and all(isinstance(s, str) for s in skills):
            return [s.strip() for s in skills if s.strip()]
    except Exception as exc:
        logger.warning("Gemini skill lookup failed for role '%s': %s", target_role, exc)
    return None


# ---------------------------------------------------------------------------
# Core service function
# ---------------------------------------------------------------------------
def analyze_skill_gap(user_id: str, target_role: str, db: Session) -> Dict[str, Any]:
    """Analyse skill gap between user's resume and target_role.

    1. Load user's active/latest successful resume extracted data.
    2. Get role skill requirements (Gemini first, hardcoded fallback).
    3. Compute matched / missing skills and readiness %.
    4. Persist to DB (upsert on user+role).
    5. Return result dict.
    """
    # ------------------------------------------------------------------
    # 1. Load resume skills
    # ------------------------------------------------------------------
    resume: Optional[Resume] = (
        db.query(Resume)
        .filter(Resume.user_id == user_id, Resume.is_active == True, Resume.parse_status == "success")
        .first()
    )
    if not resume:
        resume = (
            db.query(Resume)
            .filter(Resume.user_id == user_id, Resume.parse_status == "success")
            .order_by(Resume.uploaded_at.desc())
            .first()
        )

    user_skills: List[str] = []
    resume_id: Optional[int] = None
    if resume:
        resume_id = resume.id
        extracted: Optional[ResumeExtractedData] = resume.extracted_data
        if extracted and extracted.technical_skills:
            user_skills = [s.strip() for s in extracted.technical_skills if s]

    # Normalise for case-insensitive comparison
    user_skills_lower = {s.lower() for s in user_skills}

    # ------------------------------------------------------------------
    # 2. Get role requirements
    # ------------------------------------------------------------------
    role_key = target_role.strip().lower()
    role_skills: List[str] = _get_role_skills_via_gemini(target_role) or \
        ROLE_SKILLS.get(role_key, ROLE_SKILLS[_DEFAULT_FALLBACK_ROLE])

    # ------------------------------------------------------------------
    # 3. Compute gap
    # ------------------------------------------------------------------
    matched_skills = [s for s in role_skills if s.lower() in user_skills_lower]
    missing_skills = [s for s in role_skills if s.lower() not in user_skills_lower]

    total = len(role_skills)
    readiness_pct = int((len(matched_skills) / total) * 100) if total else 0
    priority_skills = missing_skills[:5]

    learning_roadmap = []
    for idx, skill in enumerate(missing_skills):
        learning_roadmap.append({
            "skill": skill,
            "priority": _priority_for_index(idx, len(missing_skills)),
            "resources": _get_resources_for_skill(skill),
        })

    result: Dict[str, Any] = {
        "target_role": target_role,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "readiness_pct": readiness_pct,
        "priority_skills": priority_skills,
        "learning_roadmap": learning_roadmap,
    }

    # ------------------------------------------------------------------
    # 4. Persist to DB (upsert by user_id + target_role)
    # ------------------------------------------------------------------
    if resume_id is not None:
        _upsert_skill_gap(user_id=user_id, resume_id=resume_id, result=result, db=db)

    return result


def _upsert_skill_gap(user_id: str, resume_id: int, result: Dict[str, Any], db: Session) -> None:
    """Create or update SkillGapAnalysis + LearningRoadmap + RoadmapItems."""
    target_role = result["target_role"]

    # Find existing analysis
    analysis: Optional[SkillGapAnalysis] = (
        db.query(SkillGapAnalysis)
        .filter(SkillGapAnalysis.user_id == user_id, SkillGapAnalysis.target_role == target_role)
        .first()
    )

    if analysis:
        analysis.resume_id = resume_id
        analysis.missing_skills = result["missing_skills"]
        analysis.priority_skills = result["priority_skills"]
        db.flush()

        # Remove old roadmap(s) for this analysis
        old_roadmaps = db.query(LearningRoadmap).filter(LearningRoadmap.gap_analysis_id == analysis.id).all()
        for rm in old_roadmaps:
            db.query(RoadmapItem).filter(RoadmapItem.roadmap_id == rm.id).delete()
            db.delete(rm)
        db.flush()
    else:
        analysis = SkillGapAnalysis(
            user_id=user_id,
            resume_id=resume_id,
            target_role=target_role,
            missing_skills=result["missing_skills"],
            priority_skills=result["priority_skills"],
        )
        db.add(analysis)
        db.flush()

    # Create new roadmap
    roadmap = LearningRoadmap(
        user_id=user_id,
        gap_analysis_id=analysis.id,
        title=f"Learning roadmap for {target_role}",
    )
    db.add(roadmap)
    db.flush()

    for idx, item in enumerate(result["learning_roadmap"]):
        roadmap_item = RoadmapItem(
            roadmap_id=roadmap.id,
            skill_name=item["skill"],
            resources=item["resources"],
            priority=item["priority"],
            order_index=idx,
        )
        db.add(roadmap_item)

    db.commit()
