from pydantic import BaseModel, Field


class Telemetry(BaseModel):
    rpm: int = Field(ge=0, le=10000)
    speed: float = Field(ge=0, le=300)
    coolant_temp: float = Field(ge=-40, le=150)
