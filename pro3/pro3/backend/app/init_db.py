from sqlmodel import Session, select

from .db import engine, init_db
from .models import Course, Module, Skill, Item


def seed_data() -> None:
    init_db()
    with Session(engine) as session:
        if session.exec(select(Course)).first():
            return

        course = Course(title="Foundations of Algebra", description="Adaptive algebra")
        session.add(course)
        session.commit()
        session.refresh(course)

        module = Module(course_id=course.id, title="Linear Equations", order_index=1)
        session.add(module)
        session.commit()
        session.refresh(module)

        skill_linear = Skill(name="Solve linear equations", description="ax + b = c")
        skill_eval = Skill(
            name="Evaluate expressions", description="Substitute and simplify"
        )
        session.add(skill_linear)
        session.add(skill_eval)
        session.commit()
        session.refresh(skill_linear)
        session.refresh(skill_eval)

        items = [
            Item(
                module_id=module.id,
                skill_id=skill_eval.id,
                difficulty=0.2,
                item_type="mcq",
                prompt="Evaluate: 3x + 2 when x = 4",
                answer="14",
                choices={"A": "10", "B": "12", "C": "14", "D": "16"},
            ),
            Item(
                module_id=module.id,
                skill_id=skill_linear.id,
                difficulty=0.5,
                item_type="mcq",
                prompt="Solve: 2x + 3 = 11",
                answer="4",
                choices={"A": "2", "B": "4", "C": "5", "D": "7"},
            ),
            Item(
                module_id=module.id,
                skill_id=skill_linear.id,
                difficulty=0.8,
                item_type="mcq",
                prompt="Solve: 5x - 7 = 3x + 5",
                answer="6",
                choices={"A": "2", "B": "4", "C": "6", "D": "8"},
            ),
        ]
        session.add_all(items)
        session.commit()


if __name__ == "__main__":
    seed_data()
