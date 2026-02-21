from datetime import datetime
from typing import Optional, Dict, Any, List

from sqlmodel import SQLModel


class LearnerCreate(SQLModel):
    name: str
    email: str


class CourseCreate(SQLModel):
    title: str
    description: Optional[str] = None


class ModuleCreate(SQLModel):
    course_id: int
    title: str
    order_index: int = 0


class SkillCreate(SQLModel):
    name: str
    description: Optional[str] = None


class ItemCreate(SQLModel):
    module_id: int
    skill_id: int
    difficulty: float = 0.5
    item_type: str = "mcq"
    prompt: str
    answer: Optional[str] = None
    choices: Optional[Dict[str, Any]] = None


class AttemptCreate(SQLModel):
    learner_id: int
    item_id: int
    correct: bool
    time_ms: int
    attempts: int = 1
    hint_used: bool = False
    response: Optional[Dict[str, Any]] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class EventCreate(SQLModel):
    learner_id: int
    event_type: str
    item_id: Optional[int] = None
    skill_id: Optional[int] = None
    payload: Optional[Dict[str, Any]] = None


class PolicyUpsert(SQLModel):
    course_id: int
    mastery_threshold: float = 0.75
    allow_skip: bool = False


class MasteryOut(SQLModel):
    skill_id: int
    p_mastery: float
    updated_at: datetime


class RecommendationOut(SQLModel):
    item_id: int
    skill_id: int
    difficulty: float
    prompt: str
    reason: str


class AnalyticsOverview(SQLModel):
    total_learners: int
    total_attempts: int
    avg_mastery: float
    accuracy_rate: float


class SkillAnalytics(SQLModel):
    skill_id: int
    avg_mastery: float
    attempts: int
    accuracy_rate: float


class ItemAnalytics(SQLModel):
    item_id: int
    attempts: int
    accuracy_rate: float
    avg_time_ms: float
