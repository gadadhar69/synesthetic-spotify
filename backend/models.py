from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from sqlalchemy.sql import func
from db import Base

class Track(Base):
    __tablename__ = "tracks"
    id = Column(Integer, primary_key=True, index=True)
    kind = Column(String(16), default="original")  # original | generated
    title = Column(String(256))
    artist = Column(String(256), default="")
    path = Column(String(512))
    duration = Column(Float, default=0.0)
    bpm = Column(Float, default=0.0)
    key = Column(String(16), default="")
    mood = Column(String(128), default="")
    tags = Column(String(512), default="")  # comma separated
    parent_id = Column(Integer, nullable=True)  # source track id if generated
    prompt = Column(Text, default="")
    created_at = Column(DateTime, server_default=func.now())
