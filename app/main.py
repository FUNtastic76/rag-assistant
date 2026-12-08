from fastapi import FastAPI

app = FastAPI(
    title="AI Knowledge Base Assistant",
    description="RAG-сервис для поиска ответов по загруженным документам",
    version="0.1.0",
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}