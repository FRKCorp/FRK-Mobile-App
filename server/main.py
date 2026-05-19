from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from app.api.routes import router as system_router
from app.api.routes import auth as auth_routes
from app.api.routes import users as users_routes
from app.api.routes import messages as messages_routes
from app.api.routes import files as files_routes
from app.core.config import settings
from app.core.database import Base, engine

# Создание таблиц (если бы применялась миграционная система — Alembic, этот код можно убрать)
# TODO: заменить на Alembic миграции
Base.metadata.create_all(bind=engine)

app = FastAPI(title="FRK Mobile Server", version="0.1.0")

# CORS (при необходимости расширьте)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: ограничить домены в продакшене
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключение роутеров
app.include_router(system_router)
app.include_router(auth_routes.router)
app.include_router(users_routes.router)
app.include_router(messages_routes.router)
app.include_router(files_routes.router)

# Статика: раздача файлов из uploads/
uploads_dir: Path = settings.UPLOAD_DIR
uploads_dir.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=str(uploads_dir)), name="static")
