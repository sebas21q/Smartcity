import asyncio
import json
from datetime import datetime
from typing import AsyncGenerator, Dict, List

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy import func
from sqlalchemy.orm import Session

from . import models, schemas
from .database import Base, engine, get_db

app = FastAPI(title="SmartCity Tickets")

origins = [
    "http://localhost:8000",
    "http://127.0.0.1:8000",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "*",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)


subscribers: List[asyncio.Queue] = []


def broadcast(message: Dict):
    if not subscribers:
        return
    for queue in subscribers:
        queue.put_nowait(message)


@app.post("/events", response_model=schemas.EventRead, status_code=201)
def create_event(event: schemas.EventCreate, db: Session = Depends(get_db)):
    db_event = models.Event(**event.model_dump())
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event


@app.get("/events", response_model=List[schemas.EventRead])
def list_events(db: Session = Depends(get_db)):
    events = db.query(models.Event).all()
    return events


@app.get("/events/{event_id}", response_model=schemas.EventRead)
def get_event(event_id: int, db: Session = Depends(get_db)):
    event = db.query(models.Event).filter(models.Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Evento no encontrado")
    return event


@app.post("/events/{event_id}/entries", response_model=schemas.EntryRead, status_code=201)
def register_entry(
    event_id: int,
    entry: schemas.EntryCreate,
    db: Session = Depends(get_db),
):
    event = db.query(models.Event).filter(models.Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Evento no encontrado")

    total_entries = (
        db.query(func.count(models.Entry.id))
        .filter(models.Entry.event_id == event_id)
        .scalar()
    )

    if total_entries >= event.capacity:
        raise HTTPException(status_code=400, detail="Capacidad del evento alcanzada")

    db_entry = models.Entry(event_id=event_id, **entry.model_dump())
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)

    broadcast(
        {
            "type": "entry_registered",
            "event_id": event_id,
            "timestamp": datetime.utcnow().isoformat(),
            "attendee_name": db_entry.attendee_name,
            "ticket_id": db_entry.ticket_id,
            "total_entries": total_entries + 1,
            "capacity": event.capacity,
        }
    )

    return db_entry


@app.get("/events/{event_id}/entries", response_model=List[schemas.EntryRead])
def list_entries(event_id: int, db: Session = Depends(get_db)):
    entries = (
        db.query(models.Entry)
        .filter(models.Entry.event_id == event_id)
        .order_by(models.Entry.timestamp.desc())
        .all()
    )
    return entries


@app.get("/events/{event_id}/summary", response_model=schemas.EntrySummary)
def get_event_summary(event_id: int, db: Session = Depends(get_db)):
    event = db.query(models.Event).filter(models.Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Evento no encontrado")

    total_entries = (
        db.query(func.count(models.Entry.id))
        .filter(models.Entry.event_id == event_id)
        .scalar()
    )

    return schemas.EntrySummary(
        event_id=event_id, total_entries=total_entries, capacity=event.capacity
    )


async def event_generator(request: Request) -> AsyncGenerator[str, None]:
    queue: asyncio.Queue = asyncio.Queue()
    subscribers.append(queue)
    try:
        while True:
            if await request.is_disconnected():
                break
            try:
                message = await asyncio.wait_for(queue.get(), timeout=3.0)
            except asyncio.TimeoutError:
                yield ": keep-alive\n\n"
                continue
            yield f"data: {json.dumps(message)}\n\n"
    finally:
        subscribers.remove(queue)


@app.get("/events/stream")
async def stream_events(request: Request):
    return StreamingResponse(event_generator(request), media_type="text/event-stream")
