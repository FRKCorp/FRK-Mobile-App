from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from database import SessionLocal, engine, Base
from models import User, Messages, MediaFile, Task
from schemas import (
    UserCreate, UserLogin, MessageCreate, MediaFileOut,
    UserUpdatedData, TaskCreate, TaskOut
)
from auth import hash_password, verify_password

from fastapi import UploadFile, File
from fastapi.staticfiles import StaticFiles
import shutil, uuid
from pathlib import Path
from datetime import datetime
from typing import List

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.mount("/static", StaticFiles(directory="uploads"), name="static")

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ══════════════════════════════════════════════════════════════════
#  UTILS
# ══════════════════════════════════════════════════════════════════

def task_to_dict(t: Task) -> dict:
    return {
        "id": t.id,
        "assigned_to": t.assigned_to,
        "assigned_by": t.assigned_by,
        "title": t.title,
        "description": t.description,
        "priority": t.priority,
        "deadline": t.deadline,
        "created_at": t.created_at,
        "is_completed": t.is_completed,
        "completed_at": t.completed_at,
    }

# ══════════════════════════════════════════════════════════════════
#  ОБЩИЕ
# ══════════════════════════════════════════════════════════════════

@app.get("/test")
def test():
    return {"message": "All work"}

# ══════════════════════════════════════════════════════════════════
#  СООБЩЕНИЯ
# ══════════════════════════════════════════════════════════════════

@app.post("/sendMessage")
def send_message(message: MessageCreate, db: Session = Depends(get_db)):
    new_message = Messages(
        textMessage=message.textMessage,
        fromWho=message.fromWho,
        toWho=message.toWho,
        timeMessage=message.timeMessage
    )
    db.add(new_message)
    db.commit()
    db.refresh(new_message)
    return {"response": 1, "message": "Message sent"}

@app.get("/getHistory")
def get_history(fromWho: str, toWho: str, db: Session = Depends(get_db)):
    messages = db.query(Messages).filter(
        ((Messages.fromWho == fromWho) & (Messages.toWho == toWho)) |
        ((Messages.fromWho == toWho) & (Messages.toWho == fromWho))
    ).all()
    return {
        "response": 1,
        "messages": [
            {
                "textMessage": m.textMessage,
                "fromWho": m.fromWho,
                "toWho": m.toWho,
                "timeMessage": m.timeMessage,
            }
            for m in messages
        ],
    }

@app.get("/getMessages")
def get_messages(currentUser: str, db: Session = Depends(get_db)):
    users = db.query(User).all()
    result = []
    for user in users:
        if user.username == currentUser:
            continue

        messages = db.query(Messages).filter(
            ((Messages.fromWho == currentUser) & (Messages.toWho == user.username)) |
            ((Messages.fromWho == user.username) & (Messages.toWho == currentUser))
        ).all()

        history = [
            {
                "textMessage": m.textMessage,
                "fromWho": m.fromWho,
                "toWho": m.toWho,
                "timeMessage": m.timeMessage,
            }
            for m in messages
        ]

        result.append({
            "username": user.username,
            "userInfoName": user.userInfoName,
            "userInfoAvatar": user.userInfoAvatar,
            "messageHistory": history,
        })

    return {"response": 1, "users": result}

# ══════════════════════════════════════════════════════════════════
#  АВТОРИЗАЦИЯ
# ══════════════════════════════════════════════════════════════════

@app.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == user.username).first()

    if not db_user:
        return {"response": -21, "message": "Not find user with this data", "user_id": 0}

    if not verify_password(user.password, db_user.hashed_password):
        return {"response": -22, "message": "Incorrect password", "user_id": 0}

    return {
        "response": 1,
        "message": "Login successful",
        "user_id": db_user.id,
        "email": db_user.email,
        "hashed_password": db_user.hashed_password,
        "usertype": db_user.usertype,
        "userInfoName": db_user.userInfoName,
        "userInfoSurname": db_user.userInfoSurname,
        "userInfoAvatar": db_user.userInfoAvatar,
    }

@app.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == user.email).first():
        return {"response": -11, "message": "User with same mail already exists", "user_id": 0}

    if db.query(User).filter(User.username == user.username).first():
        return {"response": -12, "message": "User with same username already exists", "user_id": 0}

    new_user = User(
        email=user.email,
        username=user.username,
        hashed_password=hash_password(user.password),
        usertype=user.usertype,
        userInfoName=user.userInfoName,
        userInfoSurname=user.userInfoSurname,
        userInfoAvatar=user.userInfoAvatar,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"response": 1, "message": "New User created", "user_id": new_user.id}

# ══════════════════════════════════════════════════════════════════
#  ОБНОВЛЕНИЕ ДАННЫХ ПОЛЬЗОВАТЕЛЯ
# ══════════════════════════════════════════════════════════════════

@app.post("/updateUserType")
def update_user_type(user_email: str, new_user_type: str, db: Session = Depends(get_db)):
    current_user = db.query(User).filter(User.email == user_email).first()
    if not current_user:
        return {"response": -1, "message": "Fail to update User Type, can't find correct user"}
    current_user.usertype = new_user_type
    db.commit()
    return {"response": 1, "message": "New User Type correctly uploaded"}

@app.post("/updateUserData")
def update_user_data(last_email: str, new_user_data: UserUpdatedData, db: Session = Depends(get_db)):
    current_user = db.query(User).filter(User.email == last_email).first()
    if not current_user:
        return {"response": -1, "message": "Fail to update User Data, can't find correct user"}

    if new_user_data.email != last_email:
        current_user.email = new_user_data.email
    current_user.username = new_user_data.username
    current_user.userInfoName = new_user_data.userInfoName
    current_user.userInfoSurname = new_user_data.userInfoSurname

    if new_user_data.password.strip():
        current_user.hashed_password = hash_password(new_user_data.password)

    db.commit()
    return {"response": 1, "message": "New User data correctly uploaded"}

@app.post("/updateAvatar")
def update_avatar(username: str, new_avatar_url: str, db: Session = Depends(get_db)):
    current_user = db.query(User).filter(User.username == username).first()
    if not current_user:
        return {"response": -1, "message": "Fail to update UserInfoAvatar, can't find correct user"}
    current_user.userInfoAvatar = new_avatar_url
    db.commit()
    return {"response": 1, "message": "New UserInfoAvatar uploaded"}

# ══════════════════════════════════════════════════════════════════
#  ФАЙЛЫ
# ══════════════════════════════════════════════════════════════════

@app.post("/uploadFile")
async def upload_file(
    owner: str,
    file_type: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    folder = UPLOAD_DIR / file_type
    folder.mkdir(parents=True, exist_ok=True)

    ext = file.filename.split(".")[-1]
    filename = f"{owner}_{uuid.uuid4().hex[:8]}.{ext}"
    filepath = folder / filename

    with filepath.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    url = f"http://45.150.36.29:8000/static/{file_type}/{filename}"

    media = MediaFile(
        filename=filename,
        owner=owner,
        file_type=file_type,
        url=url,
        uploaded_at=datetime.now().isoformat(),
    )
    db.add(media)
    db.commit()
    return {"response": 1, "url": url, "filename": filename}

@app.get("/getFile/{filename}", response_model=MediaFileOut)
def get_file(filename: str, db: Session = Depends(get_db)):
    media = db.query(MediaFile).filter(MediaFile.filename == filename).first()
    if not media:
        return {"response": -1, "message": "File not found"}
    return media

# ══════════════════════════════════════════════════════════════════
#  ЗАДАЧИ  /tasks/*
# ══════════════════════════════════════════════════════════════════

@app.post("/tasks/create")
def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    """
    Руководитель создаёт задачу и назначает её исполнителю.
    Поле priority: "low" | "medium" | "high" (по умолчанию "medium").
    """
    # Проверяем, что исполнитель существует
    assignee = db.query(User).filter(User.username == task.assigned_to).first()
    if not assignee:
        return {
            "response": -1,
            "message": f"User '{task.assigned_to}' not found",
        }

    # Проверяем, что автор существует
    author = db.query(User).filter(User.username == task.assigned_by).first()
    if not author:
        return {
            "response": -1,
            "message": f"User '{task.assigned_by}' not found",
        }

    new_task = Task(
        assigned_to=task.assigned_to,
        assigned_by=task.assigned_by,
        title=task.title,
        description=task.description,
        priority=task.priority or "medium",
        deadline=task.deadline,
        created_at=datetime.now().isoformat(),
        is_completed=False,
        completed_at=None,
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return {
        "response": 1,
        "message": "Task created successfully",
        "task": task_to_dict(new_task),
    }


@app.get("/tasks/all")
def get_all_tasks(db: Session = Depends(get_db)):
    """
    Возвращает все задачи в системе (для руководителей / администраторов).
    """
    tasks = db.query(Task).order_by(Task.created_at.desc()).all()
    return {
        "response": 1,
        "total": len(tasks),
        "tasks": [task_to_dict(t) for t in tasks],
    }


@app.get("/tasks/user/{username}")
def get_user_tasks(username: str, db: Session = Depends(get_db)):
    """
    Возвращает все задачи конкретного исполнителя.
    Опционально можно фильтровать по статусу через query-параметр is_completed.
    """
    user = db.query(User).filter(User.username == username).first()
    if not user:
        return {"response": -1, "message": f"User '{username}' not found"}

    tasks = (
        db.query(Task)
        .filter(Task.assigned_to == username)
        .order_by(Task.is_completed, Task.deadline)
        .all()
    )
    return {
        "response": 1,
        "username": username,
        "total": len(tasks),
        "tasks": [task_to_dict(t) for t in tasks],
    }


@app.get("/tasks/assigned_by/{username}")
def get_tasks_assigned_by(username: str, db: Session = Depends(get_db)):
    """
    Возвращает все задачи, которые создал конкретный руководитель.
    Удобно для отслеживания статуса своих поручений.
    """
    user = db.query(User).filter(User.username == username).first()
    if not user:
        return {"response": -1, "message": f"User '{username}' not found"}

    tasks = (
        db.query(Task)
        .filter(Task.assigned_by == username)
        .order_by(Task.is_completed, Task.deadline)
        .all()
    )
    return {
        "response": 1,
        "assigned_by": username,
        "total": len(tasks),
        "tasks": [task_to_dict(t) for t in tasks],
    }


@app.post("/tasks/{task_id}/complete")
def complete_task(task_id: int, username: str, db: Session = Depends(get_db)):
    """
    Исполнитель подтверждает выполнение задачи.
    username — это исполнитель; только он может закрыть свою задачу.
    """
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        return {"response": -1, "message": "Task not found"}

    if task.assigned_to != username:
        return {
            "response": -2,
            "message": "You are not the assignee of this task",
        }

    if task.is_completed:
        return {"response": -3, "message": "Task is already completed"}

    task.is_completed = True
    task.completed_at = datetime.now().isoformat()
    db.commit()
    db.refresh(task)

    return {
        "response": 1,
        "message": "Task marked as completed",
        "task": task_to_dict(task),
    }


@app.post("/tasks/{task_id}/reopen")
def reopen_task(task_id: int, username: str, db: Session = Depends(get_db)):
    """
    Руководитель может вернуть задачу в статус «не выполнена» (например, если результат не принят).
    username — это руководитель; только он может переоткрыть задачу.
    """
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        return {"response": -1, "message": "Task not found"}

    if task.assigned_by != username:
        return {
            "response": -2,
            "message": "Only the task creator can reopen it",
        }

    task.is_completed = False
    task.completed_at = None
    db.commit()
    db.refresh(task)

    return {
        "response": 1,
        "message": "Task reopened",
        "task": task_to_dict(task),
    }


@app.delete("/tasks/{task_id}/delete")
def delete_task(task_id: int, username: str, db: Session = Depends(get_db)):
    """
    Руководитель может удалить задачу.
    username — это руководитель; только создатель может удалить задачу.
    """
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        return {"response": -1, "message": "Task not found"}

    if task.assigned_by != username:
        return {
            "response": -2,
            "message": "Only the task creator can delete it",
        }

    db.delete(task)
    db.commit()
    return {"response": 1, "message": "Task deleted successfully"}