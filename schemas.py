from datetime import date, datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class TopicInput(BaseModel):
    title: str
    description: Optional[str] = None
    estimated_minutes: int = Field(default=60, ge=15, le=360)
    difficulty: int = Field(default=3, ge=1, le=5)


class SubjectInput(BaseModel):
    name: str
    color: str = "#4F46E5"
    priority: int = Field(default=2, ge=1, le=3)
    description: Optional[str] = None
    topics: List[TopicInput] = []


class PlanCreateRequest(BaseModel):
    title: str
    description: Optional[str] = None
    start_date: date = Field(default_factory=date.today)
    target_date: date
    daily_hours: float = Field(default=3.0, ge=0.5, le=16.0)
    rest_days: List[str] = ["Sunday"]
    subjects: List[SubjectInput]


class ScheduledSessionDTO(BaseModel):
    topic_title: str
    subject_name: str
    scheduled_date: date
    scheduled_minutes: int
    session_type: str = "new_learning"
    difficulty: int = 3


class AIPlanGenerationResponse(BaseModel):
    title: str
    summary: str
    subjects: List[SubjectInput]
    tips: List[str] = []


class FlashcardItem(BaseModel):
    front: str
    back: str
    topic: str
    subject: Optional[str] = None


class QuizQuestionItem(BaseModel):
    question: str
    options: List[str]  # 4 choices
    correct_answer: str
    explanation: str
    topic: str


class QuizGenerationResponse(BaseModel):
    title: str
    topic: str
    questions: List[QuizQuestionItem]
