from datetime import datetime
from pathlib import Path
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from sqlmodel import Session, select

from .db import get_session, init_db
from .models import (
    AdaptivePolicy,
    Attempt,
    Course,
    Event,
    Item,
    Learner,
    MasteryState,
    Module,
    Recommendation,
    Skill,
)
from .schemas import (
    AnalyticsOverview,
    AttemptCreate,
    CourseCreate,
    EventCreate,
    ItemAnalytics,
    ItemCreate,
    LearnerCreate,
    MasteryOut,
    ModuleCreate,
    PolicyUpsert,
    RecommendationOut,
    SkillAnalytics,
    SkillCreate,
)
from .services.analytics import get_item_analytics, get_overview, get_skill_analytics
from .services.kt import update_mastery
from .services.recommendation import recommend_next_item

app = FastAPI(title="Adaptive Learning Platform")

FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"
app.mount("/app", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.post("/api/learners", response_model=Learner)
def create_learner(payload: LearnerCreate, session: Session = Depends(get_session)):
    learner = Learner(name=payload.name, email=payload.email)
    session.add(learner)
    session.commit()
    session.refresh(learner)
    return learner


@app.get("/api/learners", response_model=List[Learner])
def list_learners(session: Session = Depends(get_session)):
    return session.exec(select(Learner)).all()


@app.post("/api/courses", response_model=Course)
def create_course(payload: CourseCreate, session: Session = Depends(get_session)):
    course = Course(title=payload.title, description=payload.description)
    session.add(course)
    session.commit()
    session.refresh(course)
    return course


@app.post("/api/modules", response_model=Module)
def create_module(payload: ModuleCreate, session: Session = Depends(get_session)):
    module = Module(
        course_id=payload.course_id,
        title=payload.title,
        order_index=payload.order_index,
    )
    session.add(module)
    session.commit()
    session.refresh(module)
    return module


@app.post("/api/skills", response_model=Skill)
def create_skill(payload: SkillCreate, session: Session = Depends(get_session)):
    skill = Skill(name=payload.name, description=payload.description)
    session.add(skill)
    session.commit()
    session.refresh(skill)
    return skill


@app.post("/api/items", response_model=Item)
def create_item(payload: ItemCreate, session: Session = Depends(get_session)):
    item = Item(
        module_id=payload.module_id,
        skill_id=payload.skill_id,
        difficulty=payload.difficulty,
        item_type=payload.item_type,
        prompt=payload.prompt,
        answer=payload.answer,
        choices=payload.choices,
    )
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


@app.get("/api/items/{item_id}", response_model=Item)
def get_item(item_id: int, session: Session = Depends(get_session)):
    item = session.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@app.get("/api/courses/{course_id}/items", response_model=List[Item])
def list_course_items(course_id: int, session: Session = Depends(get_session)):
    return session.exec(
        select(Item).join(Module).where(Module.course_id == course_id)
    ).all()


@app.post("/api/events", response_model=Event)
def create_event(payload: EventCreate, session: Session = Depends(get_session)):
    event = Event(
        learner_id=payload.learner_id,
        event_type=payload.event_type,
        item_id=payload.item_id,
        skill_id=payload.skill_id,
        payload=payload.payload,
    )
    session.add(event)
    session.commit()
    session.refresh(event)
    return event


@app.post("/api/attempts", response_model=MasteryOut)
def create_attempt(payload: AttemptCreate, session: Session = Depends(get_session)):
    item = session.get(Item, payload.item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    attempt = Attempt(
        learner_id=payload.learner_id,
        item_id=payload.item_id,
        correct=payload.correct,
        time_ms=payload.time_ms,
        attempts=payload.attempts,
        hint_used=payload.hint_used,
        response=payload.response,
        started_at=payload.started_at,
        completed_at=payload.completed_at or datetime.utcnow(),
    )
    session.add(attempt)
    session.commit()
    session.refresh(attempt)

    mastery, _ = update_mastery(
        session=session,
        learner_id=payload.learner_id,
        skill_id=item.skill_id,
        correct=payload.correct,
    )

    event = Event(
        learner_id=payload.learner_id,
        event_type="response_submitted",
        item_id=item.id,
        skill_id=item.skill_id,
        payload={
            "correct": payload.correct,
            "time_ms": payload.time_ms,
            "attempts": payload.attempts,
            "hint_used": payload.hint_used,
        },
    )
    session.add(event)
    session.commit()

    return MasteryOut(
        skill_id=mastery.skill_id,
        p_mastery=mastery.p_mastery,
        updated_at=mastery.updated_at,
    )


@app.get("/api/learners/{learner_id}/mastery", response_model=List[MasteryOut])
def get_mastery(learner_id: int, session: Session = Depends(get_session)):
    mastery_list = session.exec(
        select(MasteryState).where(MasteryState.learner_id == learner_id)
    ).all()
    return [
        MasteryOut(
            skill_id=mastery.skill_id,
            p_mastery=mastery.p_mastery,
            updated_at=mastery.updated_at,
        )
        for mastery in mastery_list
    ]


@app.get("/api/learners/{learner_id}/recommendations", response_model=RecommendationOut)
def get_recommendation(
    learner_id: int,
    course_id: Optional[int] = None,
    session: Session = Depends(get_session),
):
    item, reason = recommend_next_item(session, learner_id, course_id)
    if item is None:
        raise HTTPException(status_code=404, detail="No items available")

    recommendation = Recommendation(
        learner_id=learner_id,
        item_id=item.id,
        reason=reason,
    )
    session.add(recommendation)
    session.commit()

    return RecommendationOut(
        item_id=item.id,
        skill_id=item.skill_id,
        difficulty=item.difficulty,
        prompt=item.prompt,
        reason=reason,
    )


@app.post("/api/policies", response_model=AdaptivePolicy)
def upsert_policy(payload: PolicyUpsert, session: Session = Depends(get_session)):
    existing = session.exec(
        select(AdaptivePolicy).where(AdaptivePolicy.course_id == payload.course_id)
    ).first()
    if existing:
        existing.mastery_threshold = payload.mastery_threshold
        existing.allow_skip = payload.allow_skip
        session.add(existing)
        session.commit()
        session.refresh(existing)
        return existing

    policy = AdaptivePolicy(
        course_id=payload.course_id,
        mastery_threshold=payload.mastery_threshold,
        allow_skip=payload.allow_skip,
    )
    session.add(policy)
    session.commit()
    session.refresh(policy)
    return policy


@app.get("/api/analytics/overview", response_model=AnalyticsOverview)
def analytics_overview(session: Session = Depends(get_session)):
    return get_overview(session)


@app.get("/api/analytics/skill/{skill_id}", response_model=SkillAnalytics)
def analytics_skill(skill_id: int, session: Session = Depends(get_session)):
    return get_skill_analytics(session, skill_id)


@app.get("/api/analytics/item/{item_id}", response_model=ItemAnalytics)
def analytics_item(item_id: int, session: Session = Depends(get_session)):
    return get_item_analytics(session, item_id)
