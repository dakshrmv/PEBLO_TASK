import uuid
import pdfplumber
from sqlalchemy.orm import Session
from .. import models, schemas

def process_pdf(db: Session, file_path: str, filename: str, grade: int, subject: str, topic: str) -> schemas.IngestResponse:
    # 1. Create a Document record
    document_id = f"SRC_{uuid.uuid4().hex[:8].upper()}"
    new_doc = models.Document(id=document_id, filename=filename)
    db.add(new_doc)
    db.commit()

    # 2. Extract Text
    full_text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                full_text += text + "\n"
    
    # 3. Chunking (Simple block chunking of ~1000 chars roughly cleanly split by paragraphs if possible)
    chunks = split_text(full_text, chunk_size=1000)

    # 4. Save Chunks
    chunks_created = 0
    for idx, chunk_text in enumerate(chunks):
        if not chunk_text.strip():
            continue
        
        chunk_id = f"{document_id}_CH_{idx+1:02d}"
        new_chunk = models.Chunk(
            id=chunk_id,
            source_id=document_id,
            grade=grade,
            subject=subject,
            topic=topic,
            text=chunk_text.strip()
        )
        db.add(new_chunk)
        chunks_created += 1
    
    db.commit()

    return schemas.IngestResponse(
        document_id=document_id,
        filename=filename,
        chunks_created=chunks_created
    )

def split_text(text: str, chunk_size: int = 1000) -> list[str]:
    # A very basic chunker
    paragraphs = text.split("\n\n")
    chunks = []
    current_chunk = ""
    
    for p in paragraphs:
        if len(current_chunk) + len(p) > chunk_size and current_chunk:
            chunks.append(current_chunk)
            current_chunk = p + "\n\n"
        else:
            current_chunk += p + "\n\n"
            
    if current_chunk:
        chunks.append(current_chunk)
        
    return chunks
