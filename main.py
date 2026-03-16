import uuid
import logging
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Form, Depends, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List

from .database import engine, get_db
from . import models, schemas
from .services import ingestion, generation, scoring

# --- Logging ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("peblo")

# --- Database init ---
models.Base.metadata.create_all(bind=engine)

# --- App ---
app = FastAPI(
    title="Peblo Quiz Engine",
    description="AI-powered adaptive quiz engine — ingest PDFs, generate questions via LLM, and track student performance.",
    version="1.0.0",
)

# CORS — allows Swagger UI and any frontend to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Serve the frontend UI ---
_UI_PATH = Path(__file__).parent / "index.html"

@app.get("/", include_in_schema=False)
def serve_ui():
    return FileResponse(_UI_PATH, media_type="text/html")

@app.post("/ingest", response_model=schemas.IngestResponse)
async def ingest_document(
    grade: int = Form(...),
    subject: str = Form(...),
    topic: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    
    logger.info("POST /ingest — file=%s grade=%s subject=%s topic=%s", file.filename, grade, subject, topic)

    # Save the uploaded file temporarily
    temp_file_path = f"temp_{uuid.uuid4().hex}.pdf"
    with open(temp_file_path, "wb") as f:
        f.write(await file.read())
    
    try:
        response = ingestion.process_pdf(db, temp_file_path, file.filename, grade, subject, topic)
        logger.info("Ingestion complete — doc_id=%s chunks=%d", response.document_id, response.chunks_created)
        return response
    except Exception as e:
        logger.error("Ingestion failed: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")
    finally:
        import os
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)

@app.post("/generate-quiz", response_model=List[schemas.QuestionResponse])
def generate_quiz(req: schemas.GenerateRequest, db: Session = Depends(get_db)):
    logger.info("POST /generate-quiz — topic=%s num_questions=%d", req.topic, req.num_questions)
    try:
        questions = generation.generate_questions_for_topic(db, req.topic, req.num_questions)
        logger.info("Generated %d questions for topic '%s'", len(questions), req.topic)
        return questions
    except Exception as e:
        logger.error("Quiz generation failed: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error generating quiz: {str(e)}")

@app.get("/quiz", response_model=List[schemas.QuestionResponse])
def get_quiz(topic: str, difficulty: str = "easy", db: Session = Depends(get_db)):
    logger.info("GET /quiz — topic=%s difficulty=%s", topic, difficulty)
    questions = db.query(models.Question).filter(
        models.Question.chunk.has(topic=topic),
        models.Question.difficulty == difficulty
    ).all()
    
    from .services.generation import parse_options
    
    result = []
    for q in questions:
        result.append(schemas.QuestionResponse(
            id=q.id,
            question=q.question_text,
            type=q.question_type,
            options=parse_options(q.options),
            answer=q.correct_answer,
            difficulty=q.difficulty,
            source_chunk_id=q.chunk_id
        ))
    logger.info("Returning %d questions", len(result))
    return result

@app.post("/submit-answer")
def submit_answer(req: schemas.AnswerSubmit, db: Session = Depends(get_db)):
    logger.info("POST /submit-answer — student=%s question=%s", req.student_id, req.question_id)
    try:
        result = scoring.process_answer(db, req)
        logger.info("Answer result — correct=%s new_difficulty=%s", result["is_correct"], result["new_difficulty"])
        return result
    except Exception as e:
        logger.error("Answer submission failed: %s", e, exc_info=True)
        raise HTTPException(status_code=400, detail=str(e))
