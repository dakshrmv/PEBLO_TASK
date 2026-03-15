from sqlalchemy import Column, Integer, String, Text, ForeignKey, Float
from sqlalchemy.orm import relationship
from .database import Base

class Document(Base):
    __tablename__ = "documents"

    id = Column(String, primary_key=True, index=True) # e.g., SRC_001
    filename = Column(String)
    
    chunks = relationship("Chunk", back_populates="document", cascade="all, delete")

class Chunk(Base):
    __tablename__ = "chunks"

    id = Column(String, primary_key=True, index=True) # e.g., SRC_001_CH_01
    source_id = Column(String, ForeignKey("documents.id"))
    grade = Column(Integer)
    subject = Column(String)
    topic = Column(String)
    text = Column(Text)

    document = relationship("Document", back_populates="chunks")
    questions = relationship("Question", back_populates="chunk", cascade="all, delete")

class Question(Base):
    __tablename__ = "questions"

    id = Column(String, primary_key=True, index=True) # e.g., Q_001
    chunk_id = Column(String, ForeignKey("chunks.id"))
    question_text = Column(Text)
    question_type = Column(String) # MCQ, True / False, Fill in the blank
    options = Column(Text) # JSON serialized list of strings
    correct_answer = Column(String)
    difficulty = Column(String) # easy, medium, hard

    chunk = relationship("Chunk", back_populates="questions")

class Student(Base):
    __tablename__ = "students"

    id = Column(String, primary_key=True, index=True)
    name = Column(String)

class StudentPerformance(Base):
    __tablename__ = "student_performance"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    student_id = Column(String, ForeignKey("students.id"))
    topic = Column(String)
    current_difficulty = Column(String, default="easy") # easy, medium, hard

class StudentAnswer(Base):
    __tablename__ = "student_answers"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    student_id = Column(String, ForeignKey("students.id"))
    question_id = Column(String, ForeignKey("questions.id"))
    selected_answer = Column(String)
    is_correct = Column(Integer) # 1 for True, 0 for False
