from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DocumentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)


class ChunkOut(BaseModel):
    id: int
    chunk_index: int
    content: str

    model_config = ConfigDict(from_attributes=True)


class DocumentSummary(BaseModel):
    id: int
    title: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DocumentOut(DocumentSummary):
    content: str
    chunks: list[ChunkOut]

class SearchResult(BaseModel):
    chunk_id: int
    document_id: int
    document_title: str
    chunk_index: int
    content: str