from sqlalchemy import Column, Integer, String
from ..core.database import Base


class MediaFile(Base):
    __tablename__ = "media_files"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, unique=True, index=True, nullable=False)
    owner = Column(String, index=True, nullable=False)
    file_type = Column(String, index=True, nullable=False)
    url = Column(String, nullable=False)
    uploaded_at = Column(String, nullable=False)
