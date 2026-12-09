from decimal import ROUND_HALF_UP, Decimal

from ..extensions import db
from ..models import (
    Question,
    QuestionOption,
    Quiz,
    QuizAnswer,
    QuizAttempt,
    StudentTopicPerformance,
    question_topics,
)
from ..utils.helpers import num

HUNDRED = Decimal("100")
TWO_PLACES = Decimal("0.01")
WEAK_LIMIT = Decimal("50.00")


class SubmissionError(Exception):
    """Something is wrong with the submitted quiz (shown as HTTP 400)."""


def _is_id(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _percent(part, whole):
    # Same as the Java code: part * 100 / whole, 2 decimals, HALF_UP
    return (part * HUNDRED / whole).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def submit_quiz(student_id, quiz_id, answers):
    if not _is_id(quiz_id):
        raise SubmissionError("Quiz ID is required")

    quiz = db.session.get(Quiz, quiz_id)
    if quiz is None:
        raise SubmissionError("Quiz not found")

    questions = db.session.scalars(
        db.select(Question).filter_by(quiz_id=quiz_id)
    ).all()
    if not questions:
        raise SubmissionError("Quiz has no questions")

    total_marks = sum((q.marks for q in questions), Decimal("0"))
    if total_marks <= 0:
        raise SubmissionError("Quiz total marks must be greater than zero")

    if answers is None:
        answers = []
    if not isinstance(answers, list):
        raise SubmissionError("answers must be a list")

    # ---- Phase 1: check every answer first. Nothing is saved yet, so a
    # bad answer cancels the whole submission (like @Transactional in Java).
    seen_questions = set()
    checked = []  # (question_id, selected_option_id, correct)
    score = Decimal("0")

    for answer in answers:
        if not isinstance(answer, dict) or not _is_id(answer.get("questionId")):
            raise SubmissionError("Question ID is required")

        question_id = answer["questionId"]
        if question_id in seen_questions:
            raise SubmissionError("Duplicate question in submission")
        seen_questions.add(question_id)

        question = db.session.get(Question, question_id)
        if question is None:
            raise SubmissionError("Question not found")
        if question.quiz_id != quiz_id:
            raise SubmissionError("Question does not belong to this quiz")

        option_id = answer.get("selectedOptionId")
        correct = False
        if option_id is not None:
            if not _is_id(option_id):
                raise SubmissionError("selectedOptionId must be a number")
            option = db.session.get(QuestionOption, option_id)
            if option is None:
                raise SubmissionError("Option not found")
            if option.question_id != question_id:
                raise SubmissionError("Option does not belong to this question")
            correct = bool(option.is_correct)

        if correct:
            score += question.marks
        checked.append((question_id, option_id, correct))

    percentage = _percent(score, total_marks)

    # ---- Phase 2: save the attempt, the answers and the topic performance
    attempt = QuizAttempt(
        student_id=student_id,
        quiz_id=quiz_id,
        score=score,
        percentage=percentage,
    )
    db.session.add(attempt)
    db.session.flush()  # gives the attempt its id

    topic_total = {}
    topic_correct = {}

    for question_id, option_id, correct in checked:
        db.session.add(
            QuizAnswer(
                attempt_id=attempt.id,
                question_id=question_id,
                selected_option_id=option_id,
                is_correct=correct,
            )
        )

        # Topics linked to this question (question_topics table)
        topic_ids = db.session.scalars(
            db.select(question_topics.c.topic_id).where(
                question_topics.c.question_id == question_id
            )
        ).all()
        for topic_id in topic_ids:
            topic_total[topic_id] = topic_total.get(topic_id, 0) + 1
            if correct:
                topic_correct[topic_id] = topic_correct.get(topic_id, 0) + 1

    for topic_id, total in topic_total.items():
        correct_count = topic_correct.get(topic_id, 0)

        performance = db.session.scalar(
            db.select(StudentTopicPerformance).filter_by(
                student_id=student_id, topic_id=topic_id
            )
        )
        if performance is None:
            performance = StudentTopicPerformance(
                student_id=student_id,
                topic_id=topic_id,
                total_questions=0,
                correct_answers=0,
            )
            db.session.add(performance)

        updated_total = performance.total_questions + total
        updated_correct = performance.correct_answers + correct_count
        topic_percentage = _percent(Decimal(updated_correct), Decimal(updated_total))

        performance.total_questions = updated_total
        performance.correct_answers = updated_correct
        performance.score_percentage = topic_percentage
        performance.performance_status = (
            "WEAK" if topic_percentage < WEAK_LIMIT else "GOOD"
        )

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    result = attempt.to_dict()
    result["passed"] = percentage >= quiz.pass_percentage
    result["passPercentage"] = num(quiz.pass_percentage)
    return result