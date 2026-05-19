from datetime import datetime

from fastapi import APIRouter, Depends, File, Query, UploadFile
from sqlalchemy.orm import Session

from ...services.file_service import FileService
from ..dependencies import get_db

router = APIRouter(tags=["files"])
file_service = FileService()


@router.post("/uploadFile")
async def upload_file(
    owner: str = Query(...),
    file_type: str = Query(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    # Заглушка — делегируем в сервис
    return file_service.upload(db, owner=owner, file_type=file_type, file=file)


@router.get("/getFile/{filename}")
def get_file(filename: str, db: Session = Depends(get_db)):
    # Заглушка — делегируем в сервис
    meta = file_service.get_by_filename(db, filename)
    # Гарантируем ISO формат
    if isinstance(meta.get("uploaded_at"), datetime):
        meta["uploaded_at"] = meta["uploaded_at"].isoformat()
    return meta
