from sqlalchemy import Column, Integer, String, Text, Enum, DateTime, ForeignKey, JSON, DECIMAL, func, UniqueConstraint
from app.core.database import Base

class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    target_role = Column(String(150), nullable=False)
    company = Column(String(150), nullable=True)
    experience_level = Column(Enum("fresher", "junior", "mid", "senior"), nullable=False, default="fresher")
    interview_type = Column(Enum("technical", "hr", "behavioral", "project", "coding", "mixed"), nullable=False, default="technical")
    difficulty = Column(Enum("easy", "medium", "hard", "adaptive"), nullable=False, default="medium")
    total_questions = Column(Integer, nullable=False, default=5)
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="SET NULL"), nullable=True)
    job_description = Column(Text, nullable=True)
    status = Column(Enum("in_progress", "completed", "abandoned"), nullable=False, default="in_progress")
    ai_mode = Column(Enum("real", "demo"), nullable=False, default="real")
    created_at = Column(DateTime, nullable=False, server_default=func.now())
    completed_at = Column(DateTime, nullable=True)

class InterviewQuestion(Base):
    __tablename__ = "interview_questions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    question_number = Column(Integer, nullable=False)
    question_text = Column(Text, nullable=False)
    category = Column(String(100), nullable=True)
    difficulty = Column(Enum("easy", "medium", "hard"), default="medium")
    generated_at = Column(DateTime, nullable=False, server_default=func.now())

class InterviewAnswer(Base):
    __tablename__ = "interview_answers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    question_id = Column(Integer, ForeignKey("interview_questions.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    answer_text = Column(Text(length=4294967295), nullable=True)
    submitted_at = Column(DateTime, nullable=False, server_default=func.now())

    __table_args__ = (
        UniqueConstraint('question_id', 'user_id', name='uq_answer_question_user'),
    )

class InterviewEvaluation(Base):
    __tablename__ = "interview_evaluations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    answer_id = Column(Integer, ForeignKey("interview_answers.id", ondelete="CASCADE"), unique=True, nullable=False)
    relevance_score = Column(DECIMAL(4, 3), nullable=True)
    accuracy_score = Column(DECIMAL(4, 3), nullable=True)
    completeness_score = Column(DECIMAL(4, 3), nullable=True)
    covered_concepts = Column(JSON, nullable=True)
    missing_concepts = Column(JSON, nullable=True)
    strengths = Column(JSON, nullable=True)
    weaknesses = Column(JSON, nullable=True)
    suggestions = Column(Text, nullable=True)
    sample_answer = Column(Text(length=4294967295), nullable=True)
    follow_up_questions = Column(JSON, nullable=True)
    evaluated_at = Column(DateTime, nullable=False, server_default=func.now())

class InterviewReport(Base):
    __tablename__ = "interview_reports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id", ondelete="CASCADE"), unique=True, nullable=False)
    overall_score = Column(DECIMAL(5, 2), nullable=True)
    category_scores = Column(JSON, nullable=True)
    weak_topics = Column(JSON, nullable=True)
    strengths = Column(JSON, nullable=True)
    revision_plan = Column(JSON, nullable=True)
    generated_at = Column(DateTime, nullable=False, server_default=func.now())
