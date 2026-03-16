# Peblo Quiz Engine

**Author:** Tanisha Goel

An AI-powered adaptive quiz engine that ingests educational PDF content, generates intelligent quiz questions using Google Gemini LLM, and provides real-time adaptive difficulty based on student performance.

---

## Features

- **PDF Content Ingestion** - Upload educational PDFs; the engine automatically extracts text and splits it into structured chunks stored in SQLite.
- **AI Quiz Generation** - Generates MCQ, True/False, and Fill-in-the-blank questions from ingested content using Google Gemini 2.0 Flash.
- **Adaptive Difficulty** - Tracks each student's performance per topic and dynamically adjusts question difficulty (easy / medium / hard).
- **Beautiful Web UI** - A modern, dark-themed single-page interface to walk through the full workflow: upload, generate, quiz, and results.
- **RESTful API** - Clean FastAPI endpoints with automatic Swagger documentation.
- **Resilient AI Fallback** - If the Gemini API is unavailable, the system gracefully falls back to structured mock questions to ensure uninterrupted functionality.

---

## Architecture

```
peblo_quiz_engine/
├── main.py              # FastAPI app with all endpoints + serves the UI
├── database.py          # SQLAlchemy engine & session configuration
├── models.py            # ORM models (Document, Chunk, Question, Student, etc.)
├── schemas.py           # Pydantic request/response schemas
├── services/
│   ├── ingestion.py     # PDF text extraction + chunking logic
│   ├── generation.py    # Gemini LLM quiz generation
│   └── scoring.py       # Answer evaluation + adaptive difficulty engine
├── index.html           # Premium web UI (dark theme, glassmorphism)
├── sample_outputs/      # Example JSON API responses
├── requirements.txt     # Python dependencies
├── .env.example         # Environment variable template
└── .gitignore
```

### Data Flow

```
PDF Upload --> Text Extraction (pdfplumber) --> Chunking --> SQLite Storage
     |
     v
Gemini LLM --> Quiz Questions (MCQ / True-False / Fill-in-blank) --> DB
     |
     v
Student answers --> Correctness check --> Adaptive difficulty adjustment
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

---

## Setup & Installation

### 1. Clone the repository

```bash
git clone https://github.com/tanishagoel0/Peblo_Task.git
cd Peblo_Task
```

### 2. Create a virtual environment

```bash
cd peblo_quiz_engine
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` and add your Google Gemini API key:

```
LLM_API_KEY=your_gemini_api_key_here
DATABASE_URL=sqlite:///./peblo.db
```

> Get a free Gemini API key at: https://aistudio.google.com/app/apikey

### 5. Run the server

```bash
# From the PARENT directory of peblo_quiz_engine
cd ..
python -m uvicorn peblo_quiz_engine.main:app --reload --host 127.0.0.1 --port 8000
```

- **Web UI:** http://127.0.0.1:8000
- **Swagger Docs:** http://127.0.0.1:8000/docs

---

## API Endpoints

### `POST /ingest`
Upload a PDF with metadata. Extracts text, splits into chunks, and stores in the database.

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

### `GET /quiz`
Retrieve stored questions filtered by topic and difficulty.

```bash
curl "http://127.0.0.1:8000/quiz?topic=Numbers%20and%20Shapes&difficulty=easy"
```

### `POST /submit-answer`
Submit a student's answer. Evaluates correctness and adjusts difficulty.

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

---

## Adaptive Difficulty

The engine tracks performance per student per topic:

- **Correct answer** --> difficulty moves up (`easy` --> `medium` --> `hard`)
- **Wrong answer** --> difficulty moves down (`hard` --> `medium` --> `easy`)

This allows quizzes to automatically calibrate to each student's skill level.

---

## Technology Stack

| Component | Technology |
|-----------|------------|
| Backend | Python 3 + FastAPI |
| Database | SQLite via SQLAlchemy |
| LLM | Google Gemini 2.0 Flash |
| PDF Parsing | pdfplumber |
| Validation | Pydantic v2 |
| Frontend | HTML + CSS + JavaScript |

---

## Testing the Full Flow

1. Start the server with `uvicorn`
2. Open the Web UI at `/` or Swagger UI at `/docs`
3. **Step 1:** Upload a sample PDF via `POST /ingest`
4. **Step 2:** Generate questions via `POST /generate-quiz`
5. **Step 3:** Retrieve questions via `GET /quiz`
6. **Step 4:** Submit answers via `POST /submit-answer` and observe difficulty adapting

---

## Sample PDFs Included

- `peblo_pdf_grade1_math_numbers.pdf` - Grade 1 Math: Numbers and Shapes
- `peblo_pdf_grade3_science_plants_animals.pdf` - Grade 3 Science: Plants and Animals
- `peblo_pdf_grade4_english_grammar.pdf` - Grade 4 English: Grammar

---

*Built by Tanisha Goel*
