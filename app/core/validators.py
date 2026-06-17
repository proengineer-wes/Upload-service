import re
import uuid
from datetime import datetime
from pathlib import Path
from app.core.settings import settings

_SAFE_CHARS = re.compile(r"[^A-Za-z0-9._-]+")

def sanitize_filename(name: str) -> str:
    name = Path(name).name.strip()
    if not name:
        name = "file"
    safe = _SAFE_CHARS.sub("-", name)
    safe = re.sub(r"\.{2,}", ".", safe).strip(".")
    
    return safe or "file"

def validate_content_type(ct: str) -> str:
    allowed = {c.strip() for c in settings.ALLOWED_CONTENT_TYPES.split(",") if c.strip()}
    if ct not in allowed:
        raise ValueError(f"content_type '{ct}' not allowed")
    
    return ct

def build_object_key(original_filename: str) -> str:
    today = datetime.utcnow()
    safe = sanitize_filename(original_filename)
    uid = uuid.uuid4().hex
    date_prefix = f"{today:%Y/%m/%d}"
    prefix = settings.S3_PREFIX.rstrip("/") + "/" if settings.S3_PREFIX else ""
    
    return f"{prefix}{date_prefix}/{uid}__{safe}"


def validate_file_size(size_bytes: int) -> int:
    if size_bytes <= 0:
        raise ValueError("file is empty")

    max_size = settings.MAX_FILE_SIZE_MB * 1024 * 1024

    if size_bytes > max_size:
        raise ValueError(
            f"file size exceeds limit of {settings.MAX_FILE_SIZE_MB}MB"
        )

    return size_bytes


def get_file_extension(filename: str) -> str:
    safe = sanitize_filename(filename)
    return Path(safe).suffix.lower()


def validate_file_extension(filename: str) -> str:
    extension = get_file_extension(filename)

    allowed_extensions = {
        ext.strip().lower()
        for ext in settings.ALLOWED_EXTENSIONS.split(",")
        if ext.strip()
    }

    if extension not in allowed_extensions:
        raise ValueError(f"file extension '{extension}' not allowed")

    return extension


def validate_upload_file(
    filename: str,
    content_type: str,
    size_bytes: int,
) -> dict:
    safe_filename = sanitize_filename(filename)
    extension = validate_file_extension(safe_filename)
    validated_content_type = validate_content_type(content_type)
    validated_size = validate_file_size(size_bytes)

    return {
        "filename": safe_filename,
        "extension": extension,
        "content_type": validated_content_type,
        "size_bytes": validated_size,
        "object_key": build_object_key(safe_filename),
    }