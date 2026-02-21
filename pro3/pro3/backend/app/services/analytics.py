from typing import Optional

from sqlmodel import Session, select

from ..models import Attempt, MasteryState, Learner, Item
from ..schemas import AnalyticsOverview, SkillAnalytics, ItemAnalytics


def _accuracy_rate(attempts) -> float:
    if not attempts:
        return 0.0
    correct = sum(1 for attempt in attempts if attempt.correct)
    return correct / len(attempts)


def get_overview(session: Session) -> AnalyticsOverview:
    learners = session.exec(select(Learner)).all()
    attempts = session.exec(select(Attempt)).all()
    mastery = session.exec(select(MasteryState)).all()

    avg_mastery = (
        sum(ms.p_mastery for ms in mastery) / len(mastery) if mastery else 0.0
    )
    return AnalyticsOverview(
        total_learners=len(learners),
        total_attempts=len(attempts),
        avg_mastery=avg_mastery,
        accuracy_rate=_accuracy_rate(attempts),
    )


def get_skill_analytics(session: Session, skill_id: int) -> SkillAnalytics:
    attempts = session.exec(
        select(Attempt).join(Item).where(Item.skill_id == skill_id)
    ).all()

    skill_mastery = session.exec(
        select(MasteryState).where(MasteryState.skill_id == skill_id)
    ).all()
    avg_mastery = (
        sum(ms.p_mastery for ms in skill_mastery) / len(skill_mastery)
        if skill_mastery
        else 0.0
    )

    return SkillAnalytics(
        skill_id=skill_id,
        avg_mastery=avg_mastery,
        attempts=len(attempts),
        accuracy_rate=_accuracy_rate(attempts),
    )


def get_item_analytics(session: Session, item_id: int) -> ItemAnalytics:
    attempts = session.exec(
        select(Attempt).where(Attempt.item_id == item_id)
    ).all()
    avg_time = (
        sum(attempt.time_ms for attempt in attempts) / len(attempts)
        if attempts
        else 0.0
    )
    return ItemAnalytics(
        item_id=item_id,
        attempts=len(attempts),
        accuracy_rate=_accuracy_rate(attempts),
        avg_time_ms=avg_time,
    )
