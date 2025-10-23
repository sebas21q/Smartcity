from datetime import datetime
from typing import List

from pydantic import BaseModel, Field


class EntryBase(BaseModel):
    attendee_name: str = Field(..., description="Nombre del asistente")
    ticket_id: str = Field(..., description="Identificador único del ticket")


class EntryCreate(EntryBase):
    pass


class EntryRead(EntryBase):
    id: int
    timestamp: datetime

    class Config:
        from_attributes = True


class EventBase(BaseModel):
    name: str
    location: str
    start_time: datetime
    capacity: int = Field(..., gt=0, description="Capacidad total del evento")


class EventCreate(EventBase):
    pass


class EventRead(EventBase):
    id: int
    entries: List[EntryRead] = []

    class Config:
        from_attributes = True


class EntrySummary(BaseModel):
    event_id: int
    total_entries: int
    capacity: int
