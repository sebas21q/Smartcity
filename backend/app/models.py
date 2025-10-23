from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from .database import Base


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    location = Column(String(120), nullable=False)
    start_time = Column(DateTime, default=datetime.utcnow)
    capacity = Column(Integer, nullable=False)

    entries = relationship("Entry", back_populates="event", cascade="all, delete")


class Entry(Base):
    __tablename__ = "entries"

    id = Column(Integer, primary_key=True, index=True)
    attendee_name = Column(String(120), nullable=False)
    ticket_id = Column(String(80), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)

    event = relationship("Event", back_populates="entries")
