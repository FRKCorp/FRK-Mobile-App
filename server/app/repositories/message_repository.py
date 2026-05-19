# Репозиторий сообщений — только CRUD
# TODO: Реализовать реальные операции с БД через SQLAlchemy.

from typing import List
from sqlalchemy.orm import Session

from ..models import Messages


class MessageRepository:
    def create(self, db: Session, data: dict) -> Messages:
        # TODO: создать и сохранить сообщение
        msg = Messages(**data)  # заглушка
        return msg

    def get_conversation(self, db: Session, user_a: str, user_b: str) -> List[Messages]:
        # TODO: получить диалог в обе стороны
        return []

    def get_all_for_user(self, db: Session, username: str) -> List[Messages]:
        # TODO: получить все сообщения пользователя
        return []
