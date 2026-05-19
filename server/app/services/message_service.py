# Сервис сообщений
# TODO: Реализовать send(), get_history(), get_all_with_users()

from sqlalchemy.orm import Session

from ..schemas import MessageCreate


class MessageService:
    def send(self, db: Session, data: MessageCreate) -> dict:
        # TODO: сохранить сообщение
        return {"response": 1, "message": "Message sent"}

    def get_history(self, db: Session, from_who: str, to_who: str) -> dict:
        # TODO: получить всю историю диалога
        return {"response": 1, "messages": []}

    def get_all_with_users(self, db: Session, current_user: str) -> dict:
        # TODO: сформировать список чатов с последними сообщениями/историей
        return {"response": 1, "users": []}
