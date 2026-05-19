from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ...services.user_service import UserService
from ...schemas import UserUpdatedData
from ..dependencies import get_db

router = APIRouter(tags=["users"])
user_service = UserService()


@router.post("/updateUserType")
def update_user_type(
    user_email: str = Query(...),
    new_user_type: str = Query(...),
    db: Session = Depends(get_db),
):
    # Заглушка — делегируем в сервис
    return user_service.update_type(db, user_email, new_user_type)


@router.post("/updateUserData")
def update_user_data(
    last_email: str = Query(...),
    payload: UserUpdatedData = ...,
    db: Session = Depends(get_db),
):
    # Заглушка — делегируем в сервис
    return user_service.update_data(db, last_email, payload)


@router.post("/updateAvatar")
def update_avatar(
    username: str = Query(...),
    new_avatar_url: str = Query(...),
    db: Session = Depends(get_db),
):
    # Заглушка — делегируем в сервис
    return user_service.update_avatar(db, username, new_avatar_url)
