from fastapi import FastAPI, Depends, Query
from sqlalchemy.orm import Session

from app.database import Base, engine, SessionLocal
from app.models.telemetry import TelemetryReading
from app.schemas.telemetry import Telemetry

app = FastAPI()

Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
def home():
    return {"message": "OBD Telemetry API is running"}


@app.post("/telemetry")
def receive_telemetry(
    reading: Telemetry,
    db: Session = Depends(get_db)
):
    db_reading = TelemetryReading(
        rpm=reading.rpm,
        speed=reading.speed,
        coolant_temp=reading.coolant_temp
    )

    db.add(db_reading)
    db.commit()
    db.refresh(db_reading)

    return {
        "status": "saved",
        "id": db_reading.id
    }

@app.get("/telemetry")
def get_telemetry(
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db)
):
    readings = (
        db.query(TelemetryReading)
        .order_by(TelemetryReading.recorded_at.desc())
        .limit(limit)
        .all()
    )

    return readings
