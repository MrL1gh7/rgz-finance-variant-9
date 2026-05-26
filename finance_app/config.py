import os

try:
    from dotenv import load_dotenv
except ModuleNotFoundError:
    load_dotenv = None

if load_dotenv:
    load_dotenv()


DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://finance_user:finance_password@localhost:5432/finance_db",
)
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
RATE_SERVICE_URL = os.getenv("RATE_SERVICE_URL", "http://127.0.0.1:5001")
FLASK_HOST = os.getenv("FLASK_HOST", "127.0.0.1")
FLASK_PORT = int(os.getenv("FLASK_PORT", "5000"))
RATE_SERVICE_PORT = int(os.getenv("RATE_SERVICE_PORT", "5001"))
