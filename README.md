# Finance Tracker RGZ, variant 9

WEB application for a calculation and graphic assignment on finance accounting.
Variant 9 implements sorting of user operations in ascending or descending order
on the `/operations` page.

## Stack

- Python 3.12+
- Flask and Jinja templates
- PostgreSQL
- `psycopg` for database access
- Separate Flask rate service for USD/EUR conversion

## Quick start

1. Create a virtual environment and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Copy environment variables:

```powershell
Copy-Item .env.example .env
```

3. Start PostgreSQL:

```powershell
docker compose up -d db
```

4. Initialize the database:

```powershell
python -m finance_app.init_db
```

5. Start the currency service in one terminal:

```powershell
python -m finance_app.rate_service
```

6. Start the main application in another terminal:

```powershell
python -m finance_app.app
```

The main app will be available at `http://127.0.0.1:5000`.
The currency service will be available at `http://127.0.0.1:5001/rate?currency=USD`.

## Main routes

- `GET /` redirects to the operations page or login page.
- `GET, POST /reg` registers a user. JSON and form bodies are supported.
- `GET, POST /login` authenticates a user.
- `POST /logout` closes the session.
- `GET, POST /add_operation` adds an income or expense operation.
- `GET /operations?currency=RUB&sort=desc` shows operations with conversion and sorting.

## Variant 9 behavior

The `/operations` endpoint accepts the `sort` query parameter:

- `sort=desc` returns the newest operations first.
- `sort=asc` returns the oldest operations first.

The value is normalized before SQL execution. Only `ASC` and `DESC` are ever used
in `ORDER BY`, so arbitrary SQL from a query string cannot be injected.

## GitHub Pages demo

The repository also contains a static demo in `docs/index.html`. It can be
published through GitHub Pages and demonstrates the same user flow in a browser:
registration, operation creation, currency conversion, and variant 9 sorting.

GitHub Pages does not run Python, Flask, or PostgreSQL, so the static demo is not
a replacement for the backend application. The full project is started locally
with Flask and PostgreSQL using the instructions above.
