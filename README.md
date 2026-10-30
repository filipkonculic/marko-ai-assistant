# Marko AI assistant

Marko is a self-hosted assistant with retrieval-augmented chat, versioned runtime
configuration, answer feedback, document management, and optional Nextcloud
calendar event creation.

The application consists of two containers:

- `frontend`: Vue build served by Nginx, with `/api/` proxied to Django;
- `api`: Django served by Gunicorn.

PostgreSQL, the SMTP server, the OpenAI-compatible LLM endpoint, and Nextcloud are
external. A new database contains only the system records created by migrations;
demo content is not installed.

## Requirements

- Docker with Compose;
- PostgreSQL with the `pgvector` extension;
- an SMTP server;
- an OpenAI-compatible chat-completions endpoint;
- Nextcloud with CalDAV access when calendar integration is enabled.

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

For calendar event creation, configure the trusted Nextcloud server in `.env`,
then open each user's administration page and save their Nextcloud username,
app password, and writable destination calendar. App passwords are encrypted at
rest with `CONFIG_ENCRYPTION_KEY`.

## Configuration notes

- `DB_HOST` is used when Django runs directly on the host.
- `DOCKER_DB_HOST` is used inside the API container. For PostgreSQL running on
  Docker Desktop's host, use `host.docker.internal`.
- `DJANGO_ALLOWED_HOSTS` contains host names; `DJANGO_CSRF_TRUSTED_ORIGINS`
  contains complete public origins including the scheme.
- `CONFIG_ENCRYPTION_KEY` encrypts stored endpoint API keys and must remain
  unchanged after deployment.
- `NEXTCLOUD_BASE_URL` is the trusted Nextcloud server root. Keep
  `NEXTCLOUD_VERIFY_SSL=true` for HTTPS deployments; disable verification only
  for an explicitly trusted local development server.
- `CALENDAR_TIME_ZONE` must be an IANA timezone name. It controls interpretation
  of calendar requests without an explicit UTC offset.
- `EMAIL_HOST` is used when Django runs directly on the host;
  `DOCKER_EMAIL_HOST` is used inside the API container. `EMAIL_PORT` and
  `DEFAULT_FROM_EMAIL` configure the SMTP connection and sender.
- `FRONTEND_BASE_URL` is the public frontend URL used in password-reset links;
  `PASSWORD_RESET_TIMEOUT` defines their lifetime in seconds.
- The LLM does not need to be available while the application starts.

## Production checklist

- replace every placeholder credential in `.env`;
- serve the application through HTTPS;
- enable secure session and CSRF cookies, SSL redirect, and HSTS;
- keep Nextcloud certificate verification enabled;
- restrict `DJANGO_ALLOWED_HOSTS` and trusted CSRF origins to public endpoints;
- keep `.env`, database backups, and the application-data volume private.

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
