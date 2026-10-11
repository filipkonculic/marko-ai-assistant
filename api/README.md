# Assistant API

## Requirements

- Python 3.13
- PostgreSQL
- Configured OpenAI-compatible language model endpoint

## Setup

Run commands from the `api` directory.

Create the virtual environment and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Copy the environment template and enter the local database, Django, and
encryption settings:

```powershell
Copy-Item .env.example .env
```

Create the configured PostgreSQL database and ensure that `DB_USER` can create
and modify its tables. Apply migrations:

```powershell
.\.venv\Scripts\python.exe manage.py migrate
```

Create the first administrator account if needed:

```powershell
.\.venv\Scripts\python.exe manage.py createsuperuser
```

Start the configured language model endpoint, then start Django:

```powershell
.\.venv\Scripts\python.exe manage.py runserver
```
