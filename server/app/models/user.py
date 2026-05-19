from sqlalchemy import Column, Integer, String, Float
from ..core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)

    usertype = Column(String, default="worker")

    userInfoName = Column(String, default="")
    userInfoSurname = Column(String, default="")
    userInfoAvatar = Column(String, default="")

    userStatProjects = Column(Integer, default=0)
    userStatTasks = Column(Integer, default=0)
    userStatOntime = Column(Float, default=0.0)
    userCurrentEarnings = Column(Integer, default=0)
    userAllTimeEarnings = Column(Integer, default=0)
