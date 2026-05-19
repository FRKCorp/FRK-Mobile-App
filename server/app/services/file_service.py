# Сервис файлов
# TODO: Реализовать загрузку файла и сохранение метаданных

from datetime import datetime
from pathlib import Path
import uuid

from fastapi import UploadFile
from sqlalchemy.orm import Session

from ..core.config import settings


class FileService:
    def upload(self, db: Session, owner: str, file_type: str, file: UploadFile) -> dict:
        # Заглушка сохранения файла
        ext = (file.filename or "").split(".")[-1] if "." in (file.filename or "") else "bin"
        unique = uuid.uuid4().hex[:8]
        safe_owner = owner.replace(" ", "_")
        filename = f"{safe_owner}_{unique}.{ext}"
        dir_path: Path = settings.UPLOAD_DIR / file_type
        dir_path.mkdir(parents=True, exist_ok=True)
        file_path = dir_path / filename

        # В заглушке не записываем фактические байты
        # TODO: записывать file.file в file_path

        url = f"{settings.BASE_URL}/static/{file_type}/{filename}"
        return {"response": 1, "url": url, "filename": filename}

    def get_by_filename(self, db: Session, filename: str) -> dict:
        # Заглушка получения метаданных
        # TODO: получать из БД
        return {
            "filename": filename,
            "owner": "unknown",
            "file_type": "avatar",
            "url": f"{settings.BASE_URL}/static/avatar/{filename}",
            "uploaded_at": datetime.utcnow().isoformat(),
        }
