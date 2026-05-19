from pydantic import BaseModel, EmailStr


class UserBase(BaseModel):
    email: EmailStr
    username: str


class UserCreate(UserBase):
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
    email: EmailStr
    username: str
    password: str | None = None
    userInfoName: str
    userInfoSurname: str


class UserOut(BaseModel):
    id: int
    email: EmailStr
    username: str
    usertype: str
    userInfoName: str
    userInfoSurname: str
    userInfoAvatar: str

    class Config:
        from_attributes = True
