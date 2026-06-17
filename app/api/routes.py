from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.core.validators import sanitize_filename, validate_content_type, validate_file_size
from app.services.s3 import (
    build_s3_key,
    create_presigned_get_url,
    create_presigned_put_url,
    health_s3,
)

router = APIRouter(tags=["files"])


class PresignedUploadRequest(BaseModel):
    filename: str = Field(..., min_length=1)
    content_type: str = Field(..., min_length=1)
    size_bytes: int = Field(..., gt=0)


@router.post("/files/presigned-upload")
def create_upload_url(payload: PresignedUploadRequest):
    try:
        filename = sanitize_filename(payload.filename)
        content_type = validate_content_type(payload.content_type)
        validate_file_size(payload.size_bytes)

        key = build_s3_key(filename)
        upload_url = create_presigned_put_url(
            key=key,
            content_type=content_type,
        )

        return {
            "key": key,
            "filename": filename,
            "content_type": content_type,
            "upload_url": upload_url,
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/files/download-url")
def create_download_url(key: str):
    try:
        download_url = create_presigned_get_url(key=key)

        return {
            "key": key,
            "download_url": download_url,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health/s3")
def check_s3_health():
    return {
        "s3_available": health_s3(),
    }