from datetime import datetime
from typing import Optional, Dict, Any

from sqlalchemy import Column, JSON
from sqlmodel import Field, SQLModel


class Learner(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    email: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Course(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Module(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    course_id: int = Field(foreign_key="course.id")
    title: str
    order_index: int = 0


class Skill(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    description: Optional[str] = None


class PrerequisiteEdge(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    skill_id: int = Field(foreign_key="skill.id")
    prereq_skill_id: int = Field(foreign_key="skill.id")


class Item(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    module_id: int = Field(foreign_key="module.id")
    skill_id: int = Field(foreign_key="skill.id")
    difficulty: float = 0.5
    item_type: str = "mcq"
    prompt: str
    answer: Optional[str] = None
    choices: Optional[Dict[str, Any]] = Field(
        default=None, sa_column=Column(JSON)
    )


class Attempt(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    learner_id: int = Field(foreign_key="learner.id")
    item_id: int = Field(foreign_key="item.id")
    correct: bool
    time_ms: int
    attempts: int = 1
    hint_used: bool = False
    response: Optional[Dict[str, Any]] = Field(
        default=None, sa_column=Column(JSON)
    )
    started_at: Optional[datetime] = None
    completed_at: datetime = Field(default_factory=datetime.utcnow)


class MasteryState(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    learner_id: int = Field(foreign_key="learner.id")
    skill_id: int = Field(foreign_key="skill.id")
    p_mastery: float = 0.2
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class Recommendation(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    learner_id: int = Field(foreign_key="learner.id")
    item_id: int = Field(foreign_key="item.id")
    reason: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Event(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    learner_id: int = Field(foreign_key="learner.id")
    event_type: str
    item_id: Optional[int] = Field(default=None, foreign_key="item.id")
    skill_id: Optional[int] = Field(default=None, foreign_key="skill.id")
    payload: Optional[Dict[str, Any]] = Field(
        default=None, sa_column=Column(JSON)
    )
    created_at: datetime = Field(default_factory=datetime.utcnow)


class AdaptivePolicy(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    course_id: int = Field(foreign_key="course.id")
    mastery_threshold: float = 0.75
    allow_skip: bool = False
