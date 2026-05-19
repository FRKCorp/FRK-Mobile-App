from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ...services.auth_service import AuthService
from ...schemas import UserCreate, UserLogin
from ..dependencies import get_db

router = APIRouter(tags=["auth"])
auth_service = AuthService()


@router.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):
    # Заглушка — делегируем в сервис
    return auth_service.register(db, user)


@router.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    # Заглушка — делегируем в сервис
    return auth_service.login(db, user)
