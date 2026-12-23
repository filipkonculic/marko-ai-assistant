# Marko - Modular AI Assistant

<p align="center">
  <img src="https://github.com/user-attachments/assets/d173a87d-93e4-4a17-be2a-71874a1f005b" alt="Marko mascot" width="75" />
</p>

<p align="center">
  <strong>A modular AI assistant with Retrieval-Augmented Generation (RAG) and controlled agent capabilities for business environments.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Django-Backend-092E20?logo=django&logoColor=white" alt="Django Backend" />
  <img src="https://img.shields.io/badge/Vue.js-Frontend-4FC08D?logo=vuedotjs&logoColor=white" alt="Vue.js Frontend" />
  <img src="https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql&logoColor=white" alt="PostgreSQL Database" />
  <img src="https://img.shields.io/badge/Docker-Containerized-2496ED?logo=docker&logoColor=white" alt="Docker Containerized" />
</p>

## Overview

**Marko** is a self-hosted AI assistant that combines RAG-based chat, document management, and human-in-the-loop actions. It answers questions against your own documents with source references and handles calendar event creation via Nextcloud by generating structured proposals for you to approve before anything executes.

https://github.com/user-attachments/assets/c02620ca-82db-4798-ae0a-aa91e2f1bf70

## Key Features

- **Knowledge-based conversations**: RAG pipeline with semantic retrieval, reranking, grounded generation, and source references.
- **Document & knowledge management**: Document upload, versioning, chunking, indexing, and persistent vector storage.
- **Controlled agent actions**: Natural-language calendar event proposals via Nextcloud, validated and reviewed by the user before execution.
- **Administration & configuration**: User and group management, configurable OpenAI-compatible LLM endpoints, versioned runtime settings, and response feedback.

## How RAG Works

**1. Document indexing**

1. Documents are uploaded and segmented into smaller chunks.
2. Sentence Transformers generates vector embeddings for each segment.
3. Embeddings and metadata are persisted in the vector store (pgvector or NumPy).

**2. Query and response generation**

1. The user's question is embedded into a vector.
2. Candidate segments are retrieved via semantic similarity and reranked.
3. The LLM generates a grounded answer from the top context with source references.

## Technology Stack

| Area                   | Technologies                                  |
| ---------------------- | --------------------------------------------- |
| Backend & API          | Python, Django, Django REST Framework         |
| Frontend               | Vue.js 3, TypeScript, Vite, Pinia, Vue Router |
| Database & Vectors     | PostgreSQL, pgvector, NumPy                   |
| Embeddings & Reranking | Sentence Transformers                         |
| Document Processing    | python-docx                                   |
| AI Integration         | OpenAI-compatible LLM endpoints               |
| Calendar Integration   | Nextcloud, CalDAV                             |
| Deployment & Serving   | Docker, Docker Compose, Gunicorn, Nginx       |

## Architecture

<p align="center">
  <img src="https://github.com/user-attachments/assets/83982ba3-d5d3-483b-a060-3dd31884c4db" alt="Marko architecture" width="750" />
</p>

The frontend is served via Nginx and the Django backend runs behind Gunicorn, orchestrated with Docker Compose. PostgreSQL handles relational data, while vector storage can be switched between pgvector and a NumPy-based backend via configuration. External services include configurable LLM endpoints, Nextcloud, and SMTP.

## Roadmap

- Email, Slack, and Jira integrations.
- Hybrid search combining semantic and keyword retrieval.
- Support for additional document formats and knowledge sources.
- Multi-step business workflows.

## Author

**Filip Konculić** ([GitHub](https://github.com/filipkonculic))
