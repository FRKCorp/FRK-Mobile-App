from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ...services.message_service import MessageService
from ...schemas import MessageCreate
from ..dependencies import get_db

router = APIRouter(tags=["messages"])
message_service = MessageService()


@router.post("/sendMessage")
def send_message(payload: MessageCreate, db: Session = Depends(get_db)):
    # Заглушка — делегируем в сервис
    return message_service.send(db, payload)


@router.get("/getHistory")
def get_history(
    fromWho: str = Query(...),
    toWho: str = Query(...),
    db: Session = Depends(get_db),
):
    # Заглушка — делегируем в сервис
    return message_service.get_history(db, from_who=fromWho, to_who=toWho)


@router.get("/getMessages")
def get_messages(currentUser: str = Query(...), db: Session = Depends(get_db)):
    # Заглушка — делегируем в сервис
    return message_service.get_all_with_users(db, current_user=currentUser)
