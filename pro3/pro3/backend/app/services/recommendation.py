from typing import Optional, Tuple

from sqlmodel import Session, select

from ..models import AdaptivePolicy, Item, MasteryState, Module


def _get_policy_threshold(session: Session, course_id: Optional[int]) -> float:
    if course_id is None:
        return 0.75
    statement = select(AdaptivePolicy).where(AdaptivePolicy.course_id == course_id)
    policy = session.exec(statement).first()
    if policy:
        return policy.mastery_threshold
    return 0.75


def recommend_next_item(
    session: Session,
    learner_id: int,
    course_id: Optional[int] = None,
) -> Tuple[Optional[Item], str]:
    threshold = _get_policy_threshold(session, course_id)

    if course_id is None:
        items = session.exec(select(Item)).all()
    else:
        items = session.exec(
            select(Item).join(Module).where(Module.course_id == course_id)
        ).all()

    if not items:
        return None, "no_items_available"

    skill_ids = {item.skill_id for item in items}
    mastery_map = {
        ms.skill_id: ms.p_mastery
        for ms in session.exec(
            select(MasteryState).where(
                MasteryState.learner_id == learner_id,
                MasteryState.skill_id.in_(skill_ids),
            )
        ).all()
    }

    skill_mastery_pairs = [
        (skill_id, mastery_map.get(skill_id, 0.2)) for skill_id in skill_ids
    ]
    skill_mastery_pairs.sort(key=lambda pair: pair[1])

    target_skill_id, target_mastery = skill_mastery_pairs[0]
    for skill_id, mastery in skill_mastery_pairs:
        if mastery < threshold:
            target_skill_id, target_mastery = skill_id, mastery
            break

    target_difficulty = 0.4 + 0.6 * target_mastery
    candidates = [item for item in items if item.skill_id == target_skill_id]

    selected = min(
        candidates, key=lambda item: abs(item.difficulty - target_difficulty)
    )
    reason = (
        f"target_skill={target_skill_id} "
        f"mastery={target_mastery:.2f} "
        f"threshold={threshold:.2f}"
    )
    return selected, reason
