from decimal import Decimal

from ..extensions import db
from ..models import Lesson, Recommendation, StudentTopicPerformance, Topic

WEAK_SCORE = Decimal("50.00")


def generate_recommendations(student_id):
    """Same logic as the Java RecommendationService.
    Returns only the NEW recommendations created in this call."""
    generated = []

    performances = db.session.scalars(
        db.select(StudentTopicPerformance).filter_by(student_id=student_id)
    ).all()

    for performance in performances:
        score = performance.score_percentage
        if score is None:
            continue

        topic = db.session.get(Topic, performance.topic_id)
        if topic is None or topic.lesson_id is None:
            continue

        lesson = db.session.get(Lesson, topic.lesson_id)
        if lesson is None:
            continue

        existing = db.session.scalar(
            db.select(Recommendation).filter_by(
                student_id=student_id,
                topic_id=topic.id,
                lesson_id=lesson.id,
            )
        )

        # Good score: close the old recommendation, create nothing new
        if score >= WEAK_SCORE:
            if existing is not None:
                existing.is_completed = True
                existing.reason = (
                    f"Your score for {topic.name} is {score}%. "
                    "No further review is currently needed."
                )
            continue

        weak_reason = (
            f"Your score for {topic.name} is {score}%. "
            "Review this lesson to improve your understanding."
        )
        test_text = "Review the lesson and attempt its related quiz again."

        # Weak score and a recommendation already exists: refresh it
        if existing is not None:
            existing.reason = weak_reason
            existing.recommendation_test = test_text
            existing.lesson = lesson.title
            existing.is_completed = False
            continue

        # Weak score and nothing exists yet: create a new one
        recommendation = Recommendation(
            student_id=student_id,
            topic_id=topic.id,
            lesson_id=lesson.id,
            lesson=lesson.title,
            reason=weak_reason,
            recommendation_test=test_text,
            is_completed=False,
        )
        db.session.add(recommendation)
        generated.append(recommendation)

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return generated


def get_recommendations(student_id):
    return db.session.scalars(
        db.select(Recommendation)
        .filter_by(student_id=student_id)
        .order_by(Recommendation.id)
    ).all()