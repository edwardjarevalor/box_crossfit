import os


def _env(name, default=None):
    value = os.getenv(name, default)
    if isinstance(value, str):
        return value.strip().strip('"').strip("'")
    return value


class Config:
    SECRET_KEY = _env("SECRET_KEY", "dev-change-this-secret")
    SQLALCHEMY_DATABASE_URI = _env("DATABASE_URL", "sqlite:///box_crossfit.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    ACCESS_TOKEN_MAX_AGE_SECONDS = int(_env("ACCESS_TOKEN_MAX_AGE_SECONDS", "3600"))
    FLASK_DEBUG = _env("FLASK_DEBUG", "0").strip().lower() in {"1", "true", "yes", "on"}
    CORS_ORIGINS = _env(
        "CORS_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000,http://localhost:5173,http://127.0.0.1:5173",
    )

    # Limite de tamano para subida de archivos (fotos de atletas, etc.)
    MAX_CONTENT_LENGTH = int(_env("MAX_UPLOAD_SIZE_BYTES", str(5 * 1024 * 1024)))

    # Credenciales opcionales para el bootstrap del usuario root (solo se crea si estan definidas)
    ROOT_BOOTSTRAP_USERNAME = _env("ROOT_BOOTSTRAP_USERNAME", "root")
    ROOT_BOOTSTRAP_EMAIL = _env("ROOT_BOOTSTRAP_EMAIL", "root@boxcrossfit.local")
    ROOT_BOOTSTRAP_PASSWORD = _env("ROOT_BOOTSTRAP_PASSWORD")

    SMTP_ENABLED = _env("SMTP_ENABLED", "0").strip().lower() in {"1", "true", "yes", "on"}
    SMTP_HOST = _env("SMTP_HOST")
    SMTP_PORT = int(_env("SMTP_PORT", "587"))
    SMTP_USERNAME = _env("SMTP_USERNAME")
    SMTP_PASSWORD = _env("SMTP_PASSWORD")
    SMTP_FROM_EMAIL = _env("SMTP_FROM_EMAIL")
    SMTP_USE_TLS = _env("SMTP_USE_TLS", "1").strip().lower() in {"1", "true", "yes", "on"}
    SMTP_TIMEOUT_SECONDS = int(_env("SMTP_TIMEOUT_SECONDS", "15"))
