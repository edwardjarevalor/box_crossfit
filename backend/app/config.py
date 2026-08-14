import os


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-change-this-secret")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///box_crossfit.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    ACCESS_TOKEN_MAX_AGE_SECONDS = int(os.getenv("ACCESS_TOKEN_MAX_AGE_SECONDS", "3600"))
    FLASK_DEBUG = os.getenv("FLASK_DEBUG", "0").strip().lower() in {"1", "true", "yes", "on"}
    CORS_ORIGINS = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000,http://localhost:5173,http://127.0.0.1:5173",
    )

    # Limite de tamano para subida de archivos (fotos de atletas, etc.)
    MAX_CONTENT_LENGTH = int(os.getenv("MAX_UPLOAD_SIZE_BYTES", str(5 * 1024 * 1024)))

    # Credenciales opcionales para el bootstrap del usuario root (solo se crea si estan definidas)
    ROOT_BOOTSTRAP_USERNAME = os.getenv("ROOT_BOOTSTRAP_USERNAME", "root")
    ROOT_BOOTSTRAP_EMAIL = os.getenv("ROOT_BOOTSTRAP_EMAIL", "root@boxcrossfit.local")
    ROOT_BOOTSTRAP_PASSWORD = os.getenv("ROOT_BOOTSTRAP_PASSWORD")

    SMTP_ENABLED = os.getenv("SMTP_ENABLED", "0").strip().lower() in {"1", "true", "yes", "on"}
    SMTP_HOST = os.getenv("SMTP_HOST")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USERNAME = os.getenv("SMTP_USERNAME")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
    SMTP_FROM_EMAIL = os.getenv("SMTP_FROM_EMAIL")
    SMTP_USE_TLS = os.getenv("SMTP_USE_TLS", "1").strip().lower() in {"1", "true", "yes", "on"}
    SMTP_TIMEOUT_SECONDS = int(os.getenv("SMTP_TIMEOUT_SECONDS", "15"))
