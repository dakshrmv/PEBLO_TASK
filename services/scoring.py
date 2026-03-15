import logging
from sqlalchemy.orm import Session
from .. import models, schemas

logger = logging.getLogger("peblo.scoring")

def process_answer(db: Session, req: schemas.AnswerSubmit) -> dict:
    # 1. Fetch Question
    question = db.query(models.Question).filter(models.Question.id == req.question_id).first()
    if not question:
        raise ValueError(f"Question with ID {req.question_id} not found.")

    # 2. Check Answer
    is_correct = req.selected_answer.strip().lower() == question.correct_answer.strip().lower()
    logger.info("Answer check — student=%s question=%s correct=%s", req.student_id, req.question_id, is_correct)

    # 3. Fetch/Create Student
    student = db.query(models.Student).filter(models.Student.id == req.student_id).first()
    if not student:
        student = models.Student(id=req.student_id, name=f"Student {req.student_id}")
        db.add(student)
        db.commit()
        logger.info("Created new student: %s", req.student_id)
    
    # 4. Save Answer
    answer_record = models.StudentAnswer(
        student_id=req.student_id,
        question_id=req.question_id,
        selected_answer=req.selected_answer,
        is_correct=1 if is_correct else 0
    )
    db.add(answer_record)

    # 5. Adaptive Difficulty Update
    topic = question.chunk.topic
    perf = db.query(models.StudentPerformance).filter(
        models.StudentPerformance.student_id == req.student_id,
        models.StudentPerformance.topic == topic
    ).first()

    if not perf:
        perf = models.StudentPerformance(
            student_id=req.student_id,
            topic=topic,
            current_difficulty="medium"
        )
        db.add(perf)
        db.commit()

    # Adaptive Logic
    levels = ["easy", "medium", "hard"]
    current_idx = levels.index(perf.current_difficulty)
    old_difficulty = perf.current_difficulty

    if is_correct:
        new_idx = min(len(levels) - 1, current_idx + 1)
    else:
        new_idx = max(0, current_idx - 1)
        
    perf.current_difficulty = levels[new_idx]
    db.commit()

    logger.info("Difficulty transition for student=%s topic=%s: %s → %s",
                req.student_id, topic, old_difficulty, perf.current_difficulty)

    return {
        "student_id": req.student_id,
        "question_id": req.question_id,
        "is_correct": is_correct,
        "correct_answer_was": question.correct_answer,
        "new_difficulty": perf.current_difficulty
    }
