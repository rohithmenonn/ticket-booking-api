from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from app import models, database

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI()

def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/events")
def create_event(name: str, tickets: int, db: Session = Depends(get_db)):
    event = models.Event(name=name, available_tickets=tickets)
    db.add(event)
    db.commit()
    return {"event_id": event.id}

@app.post("/book")
def book_ticket(event_id: int, user_id: int, db: Session = Depends(get_db)):
    with db.begin():
        event = db.query(models.Event).filter_by(id=event_id).with_for_update().first()
        if not event or event.available_tickets <= 0:
            raise HTTPException(400, "No tickets available")

        count = db.query(models.Booking).filter_by(event_id=event_id, user_id=user_id).count()
        if count >= 2:
            raise HTTPException(400, "User limit reached")

        event.available_tickets -= 1
        db.add(models.Booking(event_id=event_id, user_id=user_id))

    return {"status": "booked"}

@app.post("/cancel")
def cancel_ticket(event_id: int, user_id: int, db: Session = Depends(get_db)):
    with db.begin():
        booking = db.query(models.Booking).filter_by(event_id=event_id, user_id=user_id).first()
        if not booking:
            raise HTTPException(404, "Booking not found")

        db.delete(booking)
        event = db.query(models.Event).filter_by(id=event_id).with_for_update().first()
        event.available_tickets += 1

    return {"status": "cancelled"}
