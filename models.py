from datetime import datetime, date
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Text,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class StudyPlan(Base):
    __tablename__ = "study_plans"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    start_date = Column(Date, nullable=False, default=date.today)
    target_date = Column(Date, nullable=False)
    daily_hours = Column(Float, nullable=False, default=3.0)
    rest_days = Column(String(100), default="Sunday")  # Comma separated day names
    status = Column(String(50), default="active")  # active, completed, archived
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    # Relationships
    subjects = relationship("Subject", back_populates="plan", cascade="all, delete-orphan")
    sessions = relationship("StudySession", back_populates="plan", cascade="all, delete-orphan")
    reviews = relationship("SpacedReview", back_populates="plan", cascade="all, delete-orphan")
    quizzes = relationship("Quiz", back_populates="plan", cascade="all, delete-orphan")


class Subject(Base):
    __tablename__ = "subjects"

    id = Column(Integer, primary_key=True, index=True)
    plan_id = Column(Integer, ForeignKey("study_plans.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(150), nullable=False)
    color = Column(String(20), default="#4F46E5")  # Hex color code
    priority = Column(Integer, default=2)  # 1=Low, 2=Medium, 3=High
    description = Column(Text, nullable=True)

    # Relationships
    plan = relationship("StudyPlan", back_populates="subjects")
    topics = relationship("Topic", back_populates="subject", cascade="all, delete-orphan")


class Topic(Base):
    __tablename__ = "topics"

    id = Column(Integer, primary_key=True, index=True)
    subject_id = Column(Integer, ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    estimated_minutes = Column(Integer, default=60)
    difficulty = Column(Integer, default=3)  # 1 to 5 scale
    mastery_score = Column(Float, default=0.0)  # 0.0 to 100.0
    status = Column(String(50), default="pending")  # pending, in_progress, completed
    order_index = Column(Integer, default=0)

    # Relationships
    subject = relationship("Subject", back_populates="topics")
    sessions = relationship("StudySession", back_populates="topic", cascade="all, delete-orphan")
    reviews = relationship("SpacedReview", back_populates="topic", cascade="all, delete-orphan")
    quizzes = relationship("Quiz", back_populates="topic", cascade="all, delete-orphan")


class StudySession(Base):
    __tablename__ = "study_sessions"

    id = Column(Integer, primary_key=True, index=True)
    plan_id = Column(Integer, ForeignKey("study_plans.id", ondelete="CASCADE"), nullable=False)
    topic_id = Column(Integer, ForeignKey("topics.id", ondelete="CASCADE"), nullable=False)
    scheduled_date = Column(Date, nullable=False, index=True)
    scheduled_minutes = Column(Integer, default=45)
    actual_minutes = Column(Integer, default=0)
    is_completed = Column(Boolean, default=False, index=True)
    completed_at = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)
    session_type = Column(String(50), default="new_learning")  # new_learning, review, practice, quiz

    # Relationships
    plan = relationship("StudyPlan", back_populates="sessions")
    topic = relationship("Topic", back_populates="sessions")


class SpacedReview(Base):
    __tablename__ = "spaced_reviews"

    id = Column(Integer, primary_key=True, index=True)
    plan_id = Column(Integer, ForeignKey("study_plans.id", ondelete="CASCADE"), nullable=False)
    topic_id = Column(Integer, ForeignKey("topics.id", ondelete="CASCADE"), nullable=False)
    scheduled_date = Column(Date, nullable=False, index=True)
    repetition_number = Column(Integer, default=0)
    interval_days = Column(Integer, default=1)
    ease_factor = Column(Float, default=2.5)
    is_completed = Column(Boolean, default=False, index=True)
    completed_at = Column(DateTime, nullable=True)
    last_rating = Column(Integer, nullable=True)  # 1=Again, 2=Hard, 3=Good, 4=Easy

    # Relationships
    plan = relationship("StudyPlan", back_populates="reviews")
    topic = relationship("Topic", back_populates="reviews")


class Quiz(Base):
    __tablename__ = "quizzes"

    id = Column(Integer, primary_key=True, index=True)
    plan_id = Column(Integer, ForeignKey("study_plans.id", ondelete="CASCADE"), nullable=False)
    topic_id = Column(Integer, ForeignKey("topics.id", ondelete="CASCADE"), nullable=True)
    title = Column(String(200), nullable=False)
    created_at = Column(DateTime, default=datetime.now)

    # Relationships
    plan = relationship("StudyPlan", back_populates="quizzes")
    topic = relationship("Topic", back_populates="quizzes")
    questions = relationship("QuizQuestion", back_populates="quiz", cascade="all, delete-orphan")
    attempts = relationship("QuizAttempt", back_populates="quiz", cascade="all, delete-orphan")


class QuizQuestion(Base):
    __tablename__ = "quiz_questions"

    id = Column(Integer, primary_key=True, index=True)
    quiz_id = Column(Integer, ForeignKey("quizzes.id", ondelete="CASCADE"), nullable=False)
    question_text = Column(Text, nullable=False)
    options_json = Column(Text, nullable=True)  # JSON array string for MCQ options
    correct_answer = Column(Text, nullable=False)
    explanation = Column(Text, nullable=True)
    question_type = Column(String(50), default="mcq")  # mcq, flashcard, short_answer

    # Relationships
    quiz = relationship("Quiz", back_populates="questions")


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"

    id = Column(Integer, primary_key=True, index=True)
    quiz_id = Column(Integer, ForeignKey("quizzes.id", ondelete="CASCADE"), nullable=False)
    score_percent = Column(Float, nullable=False)
    total_questions = Column(Integer, nullable=False)
    correct_questions = Column(Integer, nullable=False)
    attempted_at = Column(DateTime, default=datetime.now)

    # Relationships
    quiz = relationship("Quiz", back_populates="attempts")


class StudyLog(Base):
    __tablename__ = "study_logs"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False, index=True, default=date.today)
    duration_minutes = Column(Integer, nullable=False)
    notes = Column(Text, nullable=True)
    logged_at = Column(DateTime, default=datetime.now)


class UserSetting(Base):
    __tablename__ = "user_settings"

    key = Column(String(100), primary_key=True)
    value = Column(Text, nullable=False)
