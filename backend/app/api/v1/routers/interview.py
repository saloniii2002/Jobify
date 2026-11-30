"""
GenAI Interview Preparation Studio API Router.
"""
from typing import List, Optional, Dict, Any
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.models.resume import Resume, ResumeExtractedData
from app.models.interview import (
    InterviewSession,
    InterviewQuestion,
    InterviewAnswer,
    InterviewEvaluation,
    InterviewReport,
)
from app.schemas.interview import (
    InterviewConfigCreate,
    InterviewSessionResponse,
    QuestionResponse,
    AnswerCreate,
    EvaluationResponse,
    InterviewReportResponse,
    DashboardStatsResponse,
)
from app.services.interview_service import (
    generate_questions_for_session,
    evaluate_candidate_answer,
)

router = APIRouter()

@router.post("/sessions", status_code=status.HTTP_201_CREATED)
def create_session(
    payload: InterviewConfigCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Start a new GenAI interview session and generate tailored questions."""
    # Retrieve candidate skills from active resume if available
    candidate_skills: List[str] = []
    resume = (
        db.query(Resume)
        .filter(Resume.user_id == current_user.id, Resume.is_active == True, Resume.parse_status == "success")
        .first()
    )
    if resume and resume.extracted_data and resume.extracted_data.technical_skills:
        candidate_skills = resume.extracted_data.technical_skills

    session = InterviewSession(
        user_id=current_user.id,
        target_role=payload.target_role,
        company=payload.company,
        experience_level=payload.experience_level,
        interview_type=payload.interview_type,
        difficulty=payload.difficulty,
        total_questions=payload.total_questions,
        resume_id=resume.id if resume else payload.resume_id,
        job_description=payload.job_description,
        status="in_progress",
        ai_mode=payload.ai_mode,
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    # Generate questions
    raw_questions = generate_questions_for_session(
        target_role=payload.target_role,
        interview_type=payload.interview_type,
        difficulty=payload.difficulty,
        total_questions=payload.total_questions,
        candidate_skills=candidate_skills,
    )

    for q in raw_questions:
        db_q = InterviewQuestion(
            session_id=session.id,
            question_number=q["question_number"],
            question_text=q["question_text"],
            category=q.get("category", "General"),
            difficulty=q.get("difficulty", payload.difficulty),
        )
        db.add(db_q)

    db.commit()

    # Fetch created questions
    questions = (
        db.query(InterviewQuestion)
        .filter(InterviewQuestion.session_id == session.id)
        .order_by(InterviewQuestion.question_number.asc())
        .all()
    )

    return {
        "id": session.id,
        "target_role": session.target_role,
        "status": session.status,
        "total_questions": session.total_questions,
        "created_at": session.created_at.isoformat(),
        "questions": [
            {
                "id": q.id,
                "question_number": q.question_number,
                "question_text": q.question_text,
                "category": q.category,
                "difficulty": q.difficulty,
            }
            for q in questions
        ],
    }

@router.get("/sessions/{session_id}")
def get_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get full state of an interview session, including questions and submitted answers."""
    session = (
        db.query(InterviewSession)
        .filter(InterviewSession.id == session_id, InterviewSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found")

    questions = (
        db.query(InterviewQuestion)
        .filter(InterviewQuestion.session_id == session.id)
        .order_by(InterviewQuestion.question_number.asc())
        .all()
    )

    answers = (
        db.query(InterviewAnswer)
        .join(InterviewQuestion)
        .filter(InterviewQuestion.session_id == session.id, InterviewAnswer.user_id == current_user.id)
        .all()
    )
    answer_map = {a.question_id: a for a in answers}

    evaluations = (
        db.query(InterviewEvaluation)
        .filter(InterviewEvaluation.answer_id.in_([a.id for a in answers]))
        .all()
    ) if answers else []
    eval_map = {e.answer_id: e for e in evaluations}

    q_data = []
    for q in questions:
        ans = answer_map.get(q.id)
        ev = eval_map.get(ans.id) if ans else None
        q_data.append({
            "id": q.id,
            "question_number": q.question_number,
            "question_text": q.question_text,
            "category": q.category,
            "difficulty": q.difficulty,
            "answer": {
                "id": ans.id,
                "answer_text": ans.answer_text,
                "submitted_at": ans.submitted_at.isoformat(),
            } if ans else None,
            "evaluation": {
                "relevance_score": float(ev.relevance_score) if ev and ev.relevance_score else None,
                "accuracy_score": float(ev.accuracy_score) if ev and ev.accuracy_score else None,
                "completeness_score": float(ev.completeness_score) if ev and ev.completeness_score else None,
                "strengths": ev.strengths if ev else None,
                "weaknesses": ev.weaknesses if ev else None,
                "suggestions": ev.suggestions if ev else None,
                "sample_answer": ev.sample_answer if ev else None,
            } if ev else None,
        })

    return {
        "id": session.id,
        "target_role": session.target_role,
        "difficulty": session.difficulty,
        "status": session.status,
        "total_questions": session.total_questions,
        "answered_count": len(answers),
        "created_at": session.created_at.isoformat(),
        "questions": q_data,
    }

@router.post("/sessions/{session_id}/answers", status_code=status.HTTP_201_CREATED)
def submit_answer(
    session_id: int,
    payload: AnswerCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Submit an answer to an interview question and trigger immediate AI evaluation."""
    session = (
        db.query(InterviewSession)
        .filter(InterviewSession.id == session_id, InterviewSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found")

    question = (
        db.query(InterviewQuestion)
        .filter(InterviewQuestion.id == payload.question_id, InterviewQuestion.session_id == session.id)
        .first()
    )
    if not question:
        raise HTTPException(status_code=404, detail="Question not found in this session")

    # Check for existing answer
    existing_answer = (
        db.query(InterviewAnswer)
        .filter(InterviewAnswer.question_id == question.id, InterviewAnswer.user_id == current_user.id)
        .first()
    )
    if existing_answer:
        existing_answer.answer_text = payload.answer_text
        answer = existing_answer
    else:
        answer = InterviewAnswer(
            question_id=question.id,
            user_id=current_user.id,
            answer_text=payload.answer_text,
        )
        db.add(answer)
    db.commit()
    db.refresh(answer)

    # Evaluate answer
    eval_dict = evaluate_candidate_answer(
        question_text=question.question_text,
        answer_text=payload.answer_text,
        target_role=session.target_role,
        difficulty=session.difficulty,
    )

    # Upsert evaluation
    existing_eval = (
        db.query(InterviewEvaluation)
        .filter(InterviewEvaluation.answer_id == answer.id)
        .first()
    )
    if existing_eval:
        existing_eval.relevance_score = eval_dict["relevance_score"]
        existing_eval.accuracy_score = eval_dict["accuracy_score"]
        existing_eval.completeness_score = eval_dict["completeness_score"]
        existing_eval.covered_concepts = eval_dict["covered_concepts"]
        existing_eval.missing_concepts = eval_dict["missing_concepts"]
        existing_eval.strengths = eval_dict["strengths"]
        existing_eval.weaknesses = eval_dict["weaknesses"]
        existing_eval.suggestions = eval_dict["suggestions"]
        existing_eval.sample_answer = eval_dict["sample_answer"]
        evaluation = existing_eval
    else:
        evaluation = InterviewEvaluation(
            answer_id=answer.id,
            relevance_score=eval_dict["relevance_score"],
            accuracy_score=eval_dict["accuracy_score"],
            completeness_score=eval_dict["completeness_score"],
            covered_concepts=eval_dict["covered_concepts"],
            missing_concepts=eval_dict["missing_concepts"],
            strengths=eval_dict["strengths"],
            weaknesses=eval_dict["weaknesses"],
            suggestions=eval_dict["suggestions"],
            sample_answer=eval_dict["sample_answer"],
        )
        db.add(evaluation)
    db.commit()
    db.refresh(evaluation)

    return {
        "answer_id": answer.id,
        "question_id": question.id,
        "relevance_score": float(evaluation.relevance_score),
        "accuracy_score": float(evaluation.accuracy_score),
        "completeness_score": float(evaluation.completeness_score),
        "strengths": evaluation.strengths,
        "weaknesses": evaluation.weaknesses,
        "suggestions": evaluation.suggestions,
        "sample_answer": evaluation.sample_answer,
    }

@router.post("/sessions/{session_id}/complete")
def complete_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Finalize an interview session, compute the comprehensive report, and generate revision plan."""
    session = (
        db.query(InterviewSession)
        .filter(InterviewSession.id == session_id, InterviewSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    session.status = "completed"
    session.completed_at = datetime.utcnow()

    # Compute scores from all evaluations
    answers = (
        db.query(InterviewAnswer)
        .join(InterviewQuestion)
        .filter(InterviewQuestion.session_id == session.id)
        .all()
    )
    ans_ids = [a.id for a in answers]
    evals = db.query(InterviewEvaluation).filter(InterviewEvaluation.answer_id.in_(ans_ids)).all() if ans_ids else []

    if evals:
        scores = [(float(e.relevance_score) + float(e.accuracy_score) + float(e.completeness_score)) / 3.0 for e in evals]
        overall = round(sum(scores) / len(scores) * 100, 1)
    else:
        overall = 70.0

    all_strengths = []
    all_weaknesses = []
    for ev in evals:
        if isinstance(ev.strengths, list): all_strengths.extend(ev.strengths)
        if isinstance(ev.weaknesses, list): all_weaknesses.extend(ev.weaknesses)

    report = (
        db.query(InterviewReport)
        .filter(InterviewReport.session_id == session.id)
        .first()
    )
    if not report:
        report = InterviewReport(
            session_id=session.id,
            overall_score=overall,
            category_scores={
                "Technical Accuracy": round(overall * 0.95, 1),
                "Clarity & Structure": round(overall * 1.02, 1),
                "Problem Solving": round(overall * 0.98, 1),
            },
            weak_topics=list(set(all_weaknesses[:4])) if all_weaknesses else ["Edge Cases", "Production Scale"],
            strengths=list(set(all_strengths[:4])) if all_strengths else ["Clear communication", "Solid fundamentals"],
            revision_plan={
                "Immediate Focus": "Review algorithmic complexities and edge case handling.",
                "Recommended Reading": "System design trade-offs and asynchronous programming concepts.",
                "Suggested Practice": "Practice STAR technique answers for behavioral rounds.",
            },
        )
        db.add(report)
    else:
        report.overall_score = overall
    db.commit()
    db.refresh(report)

    return {
        "session_id": session.id,
        "overall_score": float(report.overall_score),
        "category_scores": report.category_scores,
        "weak_topics": report.weak_topics,
        "strengths": report.strengths,
        "revision_plan": report.revision_plan,
    }

@router.get("/sessions/{session_id}/report")
def get_session_report(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve the generated performance report for a completed session."""
    session = (
        db.query(InterviewSession)
        .filter(InterviewSession.id == session_id, InterviewSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    report = db.query(InterviewReport).filter(InterviewReport.session_id == session.id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not generated yet. Complete the session first.")

    return {
        "session_id": session.id,
        "overall_score": float(report.overall_score),
        "category_scores": report.category_scores,
        "weak_topics": report.weak_topics,
        "strengths": report.strengths,
        "revision_plan": report.revision_plan,
        "target_role": session.target_role,
        "completed_at": session.completed_at.isoformat() if session.completed_at else None,
    }

@router.get("/history")
def get_interview_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all interview sessions conducted by the authenticated candidate."""
    sessions = (
        db.query(InterviewSession)
        .filter(InterviewSession.user_id == current_user.id)
        .order_by(InterviewSession.created_at.desc())
        .all()
    )
    result = []
    for s in sessions:
        rep = db.query(InterviewReport).filter(InterviewReport.session_id == s.id).first()
        result.append({
            "id": s.id,
            "target_role": s.target_role,
            "interview_type": s.interview_type,
            "difficulty": s.difficulty,
            "status": s.status,
            "total_questions": s.total_questions,
            "overall_score": float(rep.overall_score) if rep and rep.overall_score else None,
            "created_at": s.created_at.isoformat(),
            "completed_at": s.completed_at.isoformat() if s.completed_at else None,
        })
    return result

@router.get("/stats")
def get_interview_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return high-level interview statistics for the candidate dashboard."""
    completed_sessions = (
        db.query(InterviewSession)
        .filter(InterviewSession.user_id == current_user.id, InterviewSession.status == "completed")
        .all()
    )
    total_completed = len(completed_sessions)
    if total_completed == 0:
        return {
            "total_completed": 0,
            "avg_overall_score": 0.0,
            "preparation_progress": 0.0,
        }

    session_ids = [s.id for s in completed_sessions]
    reports = db.query(InterviewReport).filter(InterviewReport.session_id.in_(session_ids)).all()
    scores = [float(r.overall_score) for r in reports if r.overall_score]
    avg_score = round(sum(scores) / len(scores), 1) if scores else 0.0

    return {
        "total_completed": total_completed,
        "avg_overall_score": avg_score,
        "preparation_progress": min(round((total_completed / 5) * 100, 1), 100.0),
    }
