# 🧠 Peblo Quiz Engine

An AI-powered adaptive quiz engine that ingests educational PDFs, generates quiz questions using Google Gemini LLM, and tracks student performance with adaptive difficulty.

## Architecture

```
peblo_quiz_engine/
├── main.py              # FastAPI app — all 4 endpoints
├── database.py          # SQLAlchemy engine & session
├── models.py            # DB models (Document, Chunk, Question, Student, etc.)
├── schemas.py           # Pydantic request/response schemas
├── services/
│   ├── ingestion.py     # PDF text extraction + chunking
│   ├── generation.py    # Google Gemini LLM quiz generation
│   └── scoring.py       # Answer evaluation + adaptive difficulty
├── sample_outputs/      # Example JSON responses from the API
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

### Data Flow

```
PDF Upload → Text Extraction (pdfplumber) → Chunking → SQLite Storage
     ↓
Gemini LLM → Quiz Questions (MCQ / True-False / Fill-in-blank) → DB
     ↓
Student answers → Correctness check → Adaptive difficulty adjustment
```

### Database Schema

| Table | Purpose |
|-------|---------|
| `documents` | Source PDF metadata |
| `chunks` | Extracted text segments with grade/subject/topic |
| `questions` | Generated quiz questions linked to source chunks |
| `students` | Student records |
| `student_performance` | Per-student, per-topic difficulty tracking |
| `student_answers` | Submitted answers with correctness flag |

## Setup

### 1. Create a virtual environment

```bash
cd peblo_quiz_engine
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment

Copy `.env.example` to `.env` and add your **Google Gemini API key**:

```
LLM_API_KEY=your_gemini_api_key_here
DATABASE_URL=sqlite:///./peblo.db
```

> Get a free Gemini API key at: https://aistudio.google.com/app/apikey

### 4. Run the server

```bash
# From the PARENT directory of peblo_quiz_engine
cd ..
python -m uvicorn peblo_quiz_engine.main:app --reload --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000/docs** for interactive Swagger UI.

## API Endpoints

### `POST /ingest`
Upload a PDF with metadata. Extracts text, splits into chunks, stores in DB.

```bash
curl -X POST http://127.0.0.1:8000/ingest \
  -F "file=@peblo_pdf_grade1_math_numbers.pdf" \
  -F "grade=1" \
  -F "subject=Math" \
  -F "topic=Numbers and Shapes"
```

**Response:**
```json
{
  "document_id": "SRC_3A1B2C4D",
  "filename": "peblo_pdf_grade1_math_numbers.pdf",
  "chunks_created": 1
}
```

### `POST /generate-quiz`
Generate quiz questions from ingested content using Google Gemini.

```bash
curl -X POST http://127.0.0.1:8000/generate-quiz \
  -H "Content-Type: application/json" \
  -d '{"topic": "Numbers and Shapes", "num_questions": 5}'
```

**Response:** Array of generated questions (MCQ, True/False, Fill in the blank).

### `GET /quiz`
Retrieve stored questions filtered by topic and difficulty.

```bash
curl "http://127.0.0.1:8000/quiz?topic=Numbers%20and%20Shapes&difficulty=easy"
```

### `POST /submit-answer`
Submit a student's answer. Evaluates correctness and adapts difficulty.

```bash
curl -X POST http://127.0.0.1:8000/submit-answer \
  -H "Content-Type: application/json" \
  -d '{"student_id": "STU_001", "question_id": "Q_XXXXXXXX", "selected_answer": "3"}'
```

**Response:**
```json
{
  "student_id": "STU_001",
  "question_id": "Q_XXXXXXXX",
  "is_correct": true,
  "correct_answer_was": "3",
  "new_difficulty": "medium"
}
```

## Adaptive Difficulty

The engine tracks per-student, per-topic difficulty:
- **Correct answer** → difficulty moves up (easy → medium → hard)
- **Wrong answer** → difficulty moves down (hard → medium → easy)

This allows quizzes to automatically calibrate to each student's level.

## Technology Stack

| Component | Technology |
|-----------|-----------|
| Backend | Python + FastAPI |
| Database | SQLite via SQLAlchemy |
| LLM | Google Gemini 2.0 Flash |
| PDF Parsing | pdfplumber |
| Validation | Pydantic v2 |

## Testing Endpoints

1. Start the server (`uvicorn`)
2. Open Swagger UI at `/docs`
3. Ingest sample PDFs via `POST /ingest`
4. Generate questions via `POST /generate-quiz`
5. Retrieve questions via `GET /quiz`
6. Submit answers via `POST /submit-answer` — observe difficulty adapting
