\# RAG Knowledge Base Assistant



Backend service for a Retrieval-Augmented Generation (RAG) knowledge base built with FastAPI and PostgreSQL. Supports document ingestion, automatic text chunking with overlap, keyword search across chunks, and cascading deletion.



\## Tech Stack



\- \*\*Python 3.12\*\* \& \*\*uv\*\*

\- \*\*FastAPI\*\* — REST API \& automatic OpenAPI/Swagger docs

\- \*\*SQLAlchemy 2.0\*\* + \*\*psycopg 3\*\* — ORM \& PostgreSQL driver

\- \*\*PostgreSQL 18\*\* — relational storage (`documents` and `chunks`)

\- \*\*Pydantic v2\*\* \& \*\*pydantic-settings\*\* — validation \& environment config

\- \*\*Pytest\*\* \& \*\*HTTPX\*\* — automated API \& unit tests



\## Project Structure



```text

rag-assistant/

├── app/

│   ├── main.py        # FastAPI app \& endpoints

│   ├── config.py      # Environment settings

│   ├── database.py    # SQLAlchemy engine \& session dependency

│   ├── models.py      # Document and Chunk ORM models

│   ├── schemas.py     # Pydantic request/response schemas

│   └── chunking.py    # Overlapping text splitter

├── tests/

│   └── test\_api.py    # Pytest suite (in-memory SQLite)

├── docker-compose.yml

├── pyproject.toml

└── .env.example

