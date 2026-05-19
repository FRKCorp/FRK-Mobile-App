from pydantic import BaseModel


class MediaFileOut(BaseModel):
    filename: str
    owner: str
    file_type: str
    url: str
    uploaded_at: str
