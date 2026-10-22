# Marko API

Run from `api` using Python 3.13:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item ..\.env.example ..\.env
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

The root `.env` is shared with the Docker deployment. Direct execution uses
`DB_HOST`; the container uses `DOCKER_DB_HOST`. The `DJANGO_SUPERUSER_*`
variables are processed only by the Docker entrypoint.

The PostgreSQL server must have pgvector installed before running migrations.
