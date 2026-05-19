# Сервис аутентификации
# TODO: Реализовать register() и login() с обращением к репозиториям и security.

from sqlalchemy.orm import Session

from ..schemas import UserCreate, UserLogin


class AuthService:
    def register(self, db: Session, user_data: UserCreate) -> dict:
        # TODO: проверить уникальность email/username, захешировать пароль, создать пользователя
        return {"response": 1, "message": "New User created", "user_id": 0}

    def login(self, db: Session, creds: UserLogin) -> dict:
        # TODO: найти пользователя и проверить пароль
        # Возвращать безопасный ответ без hashed_password
        return {
            "response": 1,
            "message": "Login successful",
            "user_id": 0,
            "email": "user@example.com",
            "usertype": "worker",
            "userInfoName": "Имя",
            "userInfoSurname": "Фамилия",
            "userInfoAvatar": "",
        }
