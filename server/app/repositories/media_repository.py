# Репозиторий медиафайлов — только CRUD
# TODO: Реализовать реальные операции с БД через SQLAlchemy.

from typing import Optional
from sqlalchemy.orm import Session

from ..models import MediaFile


class MediaRepository:
    def create(self, db: Session, data: dict) -> MediaFile:
        # TODO: создать и сохранить медиафайл
        mf = MediaFile(**data)  # заглушка
        return mf

    def get_by_filename(self, db: Session, filename: str) -> Optional[MediaFile]:
        # TODO: получить по имени файла
        return None
