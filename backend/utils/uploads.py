import uuid
from pathlib import Path

from werkzeug.utils import secure_filename

ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}

STATIC_ROOT = Path(__file__).resolve().parents[2] / "frontend" / "static"


def _extension_of(filename):
    if not filename or "." not in filename:
        return ""
    return filename.rsplit(".", 1)[1].lower()


def save_image_upload(file_storage, subfolder):
    """Guarda una imagen subida por el usuario dentro de frontend/static/uploads/<subfolder>.

    Valida la extension contra una whitelist y genera un nombre unico para evitar
    colisiones y sobrescritura/path traversal. Devuelve la URL publica relativa (/static/...).
    """
    if not file_storage or not file_storage.filename:
        raise ValueError("No se recibio ningun archivo")

    extension = _extension_of(file_storage.filename)
    if extension not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValueError("Formato de imagen no permitido. Usa png, jpg, jpeg, gif o webp")

    safe_name = secure_filename(file_storage.filename)
    unique_name = f"{uuid.uuid4().hex}_{safe_name}" if safe_name else f"{uuid.uuid4().hex}.{extension}"

    target_dir = STATIC_ROOT / "uploads" / subfolder
    target_dir.mkdir(parents=True, exist_ok=True)

    destination = target_dir / unique_name
    file_storage.save(destination)

    return f"/static/uploads/{subfolder}/{unique_name}"
