from sqlalchemy import Column, Integer, String
from ..core.database import Base


class Messages(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    textMessage = Column(String, nullable=False)
    fromWho = Column(String, nullable=False, index=True)
    toWho = Column(String, nullable=False, index=True)
    timeMessage = Column(String, nullable=False)
