# Сервис пользователей
# TODO: Реализовать update_type(), update_data(), update_avatar()

from sqlalchemy.orm import Session

from ..schemas import UserUpdatedData


class UserService:
    def update_type(self, db: Session, user_email: str, new_user_type: str) -> dict:
        # TODO: найти по email и обновить usertype
        return {"response": 1, "message": "New User Type correctly uploaded"}

    def update_data(self, db: Session, last_email: str, data: UserUpdatedData) -> dict:
        # TODO: найти пользователя, обновить поля, условно обновить пароль
        return {"response": 1, "message": "New User data correctly uploaded"}

    def update_avatar(self, db: Session, username: str, new_avatar_url: str) -> dict:
        # TODO: найти по username и обновить userInfoAvatar
        return {"response": 1, "message": "New UserInfoAvatar uploaded"}
