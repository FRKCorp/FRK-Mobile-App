# Репозиторий пользователя — только CRUD. Бизнес-логики здесь быть не должно.
# TODO: Реализовать реальные операции с БД через SQLAlchemy.

from typing import Optional
from sqlalchemy.orm import Session

from ..models import User


class UserRepository:
    def get_by_email(self, db: Session, email: str) -> Optional[User]:
        # TODO: реализовать запрос к БД
        return None

    def get_by_username(self, db: Session, username: str) -> Optional[User]:
        # TODO: реализовать запрос к БД
        return None

    def create(self, db: Session, data: dict) -> User:
        # TODO: создать и сохранить пользователя
        user = User(**data)  # заглушка
        return user

    def update(self, db: Session, user: User, data: dict) -> User:
        # TODO: обновить и сохранить пользователя
        for k, v in data.items():
            setattr(user, k, v)
        return user
