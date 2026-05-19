from pydantic import BaseModel
from typing import Optional

class UserCreate(BaseModel):
    email: str
    username: str
    password: str
    usertype: str
    userInfoName: str
    userInfoSurname: str
    userInfoAvatar: str
    userStatProjects: int
    userStatTasks: int
    userStatOntime: float
    userCurrentEarnings: int
    userAllTimeEarnings: int

class UserLogin(BaseModel):
    username: str
    password: str

class UserUpdatedData(BaseModel):
    email: str
    username: str
    password: str
    userInfoName: str
    userInfoSurname: str

class MessageCreate(BaseModel):
    textMessage: str
    fromWho: str
    toWho: str
    timeMessage: str

class MediaFileOut(BaseModel):
    filename: str
    owner: str
    file_type: str
    url: str
    uploaded_at: str

# ───────────────────────────── Task ─────────────────────────────

class TaskCreate(BaseModel):
    assigned_to: str            # username исполнителя
    assigned_by: str            # username руководителя
    title: str
    description: str
    priority: Optional[str] = "medium"   # "low" | "medium" | "high"
    deadline: str               # ISO-строка: "2025-06-30T18:00:00"

class TaskOut(BaseModel):
    id: int
    assigned_to: str
    assigned_by: str
    title: str
    description: str
    priority: str
    deadline: str
    created_at: str
    is_completed: bool
    completed_at: Optional[str] = None

    class Config:
        from_attributes = True