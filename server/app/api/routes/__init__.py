from fastapi import APIRouter

router = APIRouter()

# Маршрут для проверки системы
@router.get("/test")
def test():
    return {"message": "All work"}
