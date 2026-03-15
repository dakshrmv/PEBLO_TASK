from pydantic import BaseModel
from typing import List, Optional

class QuestionBase(BaseModel):
    question: str
    type: str # MCQ, True/False, Fill in the blank
    options: Optional[List[str]] = None
    answer: str
    difficulty: str
    source_chunk_id: str

class QuestionCreate(QuestionBase):
    pass

class QuestionResponse(QuestionBase):
    id: str

    class Config:
        from_attributes = True

class AnswerSubmit(BaseModel):
    student_id: str
    question_id: str
    selected_answer: str

class IngestResponse(BaseModel):
    document_id: str
    filename: str
    chunks_created: int

class GenerateRequest(BaseModel):
    topic: str
    num_questions: int = 5
