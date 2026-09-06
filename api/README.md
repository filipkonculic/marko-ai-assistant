# Northwind Assistant API

Django API for the existing local Northwind RAG assistant.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run

```powershell
.\.venv\Scripts\python.exe manage.py runserver
```

Send a question to `POST /api/questions/`:

```json
{
  "question": "What is the password policy?"
}
```

## Ingestion

Call ingestion from Python after Django has been initialized:

```python
from django.conf import settings

from config.assistant_configuration import AssistantConfiguration
from knowledge.ingestion import ingest_documents
from vector.factory import create_vector_store

configuration = AssistantConfiguration.from_environment(settings.BASE_DIR)
vector_store = create_vector_store(configuration.retrieval_index)
result = ingest_documents(configuration, vector_store, settings.RAG_DOCS_DIR)
```

The callable uses the configured vector store. The NumPy implementation produces
the existing `chunks.jsonl` and `rag_index.npz` formats; a future database-backed
implementation can store the same chunks and embeddings without changing ingestion.

Source documents belong in `resources/documents/`. Generated index files are
stored in `var/indexes/`.

## Configuration

Edit `.env` to change the required values. `environment.py` contains no fallback
configuration: missing values produce a configuration error. Static Django
settings and the immutable `AssistantConfiguration` object are kept separate. A
database-backed configuration can later construct the same object.

## Checks

```powershell
.\.venv\Scripts\python.exe manage.py check
```
