from datetime import datetime
from typing import Tuple

from sqlmodel import Session, select

from ..models import MasteryState


def _bkt_update(
    p_mastery: float,
    correct: bool,
    p_guess: float = 0.2,
    p_slip: float = 0.1,
    p_learn: float = 0.15,
) -> float:
    if correct:
        numerator = p_mastery * (1 - p_slip)
        denominator = numerator + (1 - p_mastery) * p_guess
        p_mastery = numerator / denominator if denominator > 0 else p_mastery
    else:
        numerator = p_mastery * p_slip
        denominator = numerator + (1 - p_mastery) * (1 - p_guess)
        p_mastery = numerator / denominator if denominator > 0 else p_mastery

    p_mastery = p_mastery + (1 - p_mastery) * p_learn
    return min(max(p_mastery, 0.0), 1.0)


def update_mastery(
    session: Session,
    learner_id: int,
    skill_id: int,
    correct: bool,
) -> Tuple[MasteryState, float]:
    statement = select(MasteryState).where(
        MasteryState.learner_id == learner_id,
        MasteryState.skill_id == skill_id,
    )
    mastery = session.exec(statement).first()

    if mastery is None:
        mastery = MasteryState(
            learner_id=learner_id, skill_id=skill_id, p_mastery=0.2
        )
        session.add(mastery)
        session.commit()
        session.refresh(mastery)

    updated = _bkt_update(mastery.p_mastery, correct)
    mastery.p_mastery = updated
    mastery.updated_at = datetime.utcnow()
    session.add(mastery)
    session.commit()
    session.refresh(mastery)
    return mastery, updated
