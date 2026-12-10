from fastapi import Depends, FastAPI, HTTPException, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.chunking import split_text
from app.database import Base, engine, get_db
from app.models import Chunk, Document
from app.schemas import DocumentCreate, DocumentOut, DocumentSummary, SearchResult

Base.metadata.create_all(bind=engine)

app = FastAPI(title="RAG Knowledge Base Assistant")


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post(
    "/documents",
    response_model=DocumentOut,
    status_code=status.HTTP_201_CREATED,
)
def create_document(payload: DocumentCreate, db: Session = Depends(get_db)):
    doc = Document(title=payload.title, content=payload.content)
    for idx, chunk_text in enumerate(split_text(payload.content)):
        doc.chunks.append(Chunk(chunk_index=idx, content=chunk_text))

    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


@app.get("/documents", response_model=list[DocumentSummary])
def list_documents(db: Session = Depends(get_db)):
    stmt = select(Document).order_by(Document.id.desc())
    return db.scalars(stmt).all()


@app.get("/documents/{document_id}", response_model=DocumentOut)
def get_document(document_id: int, db: Session = Depends(get_db)):
    stmt = (
        select(Document)
        .options(selectinload(Document.chunks))
        .where(Document.id == document_id)
    )
    doc = db.scalar(stmt)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc

@app.get("/search", response_model=list[SearchResult])
def search_chunks(
    q: str = Query(..., min_length=1, max_length=200),
    limit: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_db),
):
    stmt = (
        select(Chunk, Document.title)
        .join(Document, Chunk.document_id == Document.id)
        .where(Chunk.content.ilike(f"%{q}%"))
        .limit(limit)
    )
    rows = db.execute(stmt).all()
    return [
        SearchResult(
            chunk_id=chunk.id,
            document_id=chunk.document_id,
            document_title=doc_title,
            chunk_index=chunk.chunk_index,
            content=chunk.content,
        )
        for chunk, doc_title in rows
    ]


@app.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(document_id: int, db: Session = Depends(get_db)):
    doc = db.get(Document, document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    db.delete(doc)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)