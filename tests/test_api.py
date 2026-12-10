import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.chunking import split_text
from app.database import Base, get_db
from app.main import app

TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def test_split_text_overlap():
    text = "a" * 600
    chunks = split_text(text, chunk_size=500, overlap=50)
    assert len(chunks) == 2
    assert len(chunks[0]) == 500
    assert len(chunks[1]) == 150


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_and_get_document():
    payload = {"title": "FastAPI Guide", "content": "FastAPI works great with PostgreSQL."}
    create_res = client.post("/documents", json=payload)
    assert create_res.status_code == 201
    doc_id = create_res.json()["id"]

    get_res = client.get(f"/documents/{doc_id}")
    assert get_res.status_code == 200
    assert get_res.json()["title"] == "FastAPI Guide"
    assert len(get_res.json()["chunks"]) == 1


def test_search_chunks():
    client.post(
        "/documents",
        json={"title": "RAG Notes", "content": "PostgreSQL stores documents and text chunks."},
    )
    res = client.get("/search", params={"q": "postgresql"})
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 1
    assert data[0]["document_title"] == "RAG Notes"


def test_delete_document_and_404():
    create_res = client.post("/documents", json={"title": "Temp", "content": "Delete me"})
    doc_id = create_res.json()["id"]

    del_res = client.delete(f"/documents/{doc_id}")
    assert del_res.status_code == 204

    missing_res = client.get(f"/documents/{doc_id}")
    assert missing_res.status_code == 404


def test_validation_error_422():
    res = client.post("/documents", json={"title": "", "content": ""})
    assert res.status_code == 422