# Безопасность: хеширование и проверка паролей
# Для разработки добавлен безопасный импорт passlib. В проде используйте bcrypt.
# TODO: Заменить fallback на полноценное использование passlib[bcrypt] после установки зависимостей.

from typing import Optional

try:
    from passlib.context import CryptContext

    _pwd_context: Optional["CryptContext"] = CryptContext(schemes=["bcrypt"], deprecated="auto")
except Exception:  # pragma: no cover - пассивный fallback
    _pwd_context = None


def hash_password(password: str) -> str:
    if _pwd_context:
        return _pwd_context.hash(password)
    # Fallback (НЕ ИСПОЛЬЗОВАТЬ в продакшене)
    # TODO: удалить fallback после подключения passlib
    import hashlib

    return "sha256$" + hashlib.sha256(password.encode("utf-8")).hexdigest()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    if _pwd_context and not hashed_password.startswith("sha256$"):
        return _pwd_context.verify(plain_password, hashed_password)
    # Fallback-проверка для sha256$
    # TODO: удалить fallback после подключения passlib
    import hashlib

    return hashed_password == "sha256$" + hashlib.sha256(plain_password.encode("utf-8")).hexdigest()
