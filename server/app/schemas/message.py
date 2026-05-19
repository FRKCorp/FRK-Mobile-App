from pydantic import BaseModel


class MessageCreate(BaseModel):
    textMessage: str
    fromWho: str
    toWho: str
    timeMessage: str


class MessageOut(MessageCreate):
    id: int | None = None

    class Config:
        from_attributes = True
