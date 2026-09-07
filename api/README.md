# Assistant API

Django REST backend for a local company knowledge assistant.

## Setup

Run commands from the `api` directory. For a new installation, copy
`.env.example` to `.env` and fill in the required settings. Keep an existing
`.env` when updating.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run

Start the local PostgreSQL server and create a database named `assistant`.
Configure `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, and `DB_PORT` in `.env`
using `.env.example` as a reference. The database user must have access to the
database and permission to create tables for future Django migrations.

Database configuration is loaded by `config/environment.py`. The RAG vector
index continues to use its existing configured storage; it is not stored in
PostgreSQL by this change.

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

Start the configured local language model server before asking questions.

After signing in, send a question to `POST /api/assistant/question/` with the session
cookie and an `X-CSRFToken` header:

```json
{
  "question": "What is the password policy?"
}
```

## First account and API access

Create the first Django account once (separate from the PostgreSQL user):

```powershell
.\.venv\Scripts\python.exe manage.py createsuperuser
```

Obtain a CSRF token from `GET /api/auth/csrf/`, then submit `username` and
`password` as JSON to `POST /api/auth/login/`. Preserve cookies and send
`X-CSRFToken` on POST requests, including login. After login, use the new
`csrfToken` returned in the response. Inspect your account with
`GET /api/auth/me/` and sign out with `POST /api/auth/logout/`.

## Ingestion

Place source files in `resources/documents/`. Open a Django shell with
`python manage.py shell`, then run:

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

## Checks

```powershell
.\.venv\Scripts\python.exe manage.py check
```
