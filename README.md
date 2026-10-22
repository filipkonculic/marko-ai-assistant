# Marko AI assistant

The application consists of two containers:

- `frontend`: Vue build served by Nginx, with `/api/` proxied to Django;
- `api`: Django served by Gunicorn.

PostgreSQL, the SMTP server, and the OpenAI-compatible LLM endpoint are
external. A new database contains only the system records created by
migrations; demo content is not installed.

## Deployment

```powershell
Copy-Item .env.example .env
docker compose up -d --build
```

Before starting, configure the database, SMTP server, public host/origin,
frontend URL, secrets, and initial administrator in `.env`. The API applies
migrations and creates the administrator automatically. The account is created
only when its username does not already exist.

The external PostgreSQL server must have the pgvector server extension
installed before the API applies migrations.

Generate the required secrets with:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(64))"
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

After signing in, configure the LLM endpoint, profile, permissions, and
documents through the application.

## Configuration notes

- `DB_HOST` is used when Django runs directly on the host.
- `DOCKER_DB_HOST` is used inside the API container. For PostgreSQL running on
  Docker Desktop's host, use `host.docker.internal`.
- `DJANGO_ALLOWED_HOSTS` contains host names; `DJANGO_CSRF_TRUSTED_ORIGINS`
  contains complete public origins including the scheme.
- `CONFIG_ENCRYPTION_KEY` encrypts stored endpoint API keys and must remain
  unchanged after deployment.
- `EMAIL_HOST` is used when Django runs directly on the host;
  `DOCKER_EMAIL_HOST` is used inside the API container. `EMAIL_PORT` and
  `DEFAULT_FROM_EMAIL` configure the SMTP connection and sender.
- `FRONTEND_BASE_URL` is the public frontend URL used in password-reset links;
  `PASSWORD_RESET_TIMEOUT` defines their lifetime in seconds.
- The LLM does not need to be available while the application starts.

## Persistent data

PostgreSQL stores application records and pgvector embeddings. The
`application-data` volume stores documents, NumPy vector indexes, and downloaded
embedding/reranking models. Back up both PostgreSQL and the application volume.

Do not run `docker compose down --volumes` unless those runtime files should be
deleted.

Changing `DJANGO_SUPERUSER_PASSWORD` after account creation does not change the
existing password. Use Django's `changepassword` command instead.

Local API and frontend startup details are in `api/README.md` and
`frontend/README.md`.
