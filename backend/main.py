from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()


class Telemetry(BaseModel):
    rpm: int
    speed: float
    coolant_temp: float


@app.get("/")
def home():
    return {"message": "OBD Telemetry API is running"}


@app.post("/telemetry")
def receive_telemetry(reading: Telemetry):
    print(reading)
    return {"status": "received"}
