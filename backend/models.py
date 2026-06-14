from pydantic import BaseModel, Field
from typing import Optional


class Position3D(BaseModel):
    x: float
    y: float
    z: float


class WallMaterials(BaseModel):
    floor: dict[str, float]
    ceiling: dict[str, float]
    front: dict[str, float]
    back: dict[str, float]
    left: dict[str, float]
    right: dict[str, float]


class RoomConfig(BaseModel):
    id: Optional[int] = None
    name: str = "Untitled"
    length: float = Field(gt=0, description="Lx in meters")
    width: float = Field(gt=0, description="Ly in meters")
    height: float = Field(gt=0, description="Lz in meters")
    source: Position3D
    receiver: Position3D
    materials: WallMaterials
    ism_order: int = Field(default=2, ge=1, le=4)
    room_usage: str = Field(default="recording", description="recording/mixing/broadcast/music/theater")


class RIRResult(BaseModel):
    time_axis: list[float]
    impulse_response: list[float]
    sample_rate: int


class RT60Result(BaseModel):
    frequencies: list[str]
    sabine: list[float]
    eyring: list[float]
    recommended: list[float]


class RoomMode(BaseModel):
    frequency: float
    nx: int
    ny: int
    nz: int
    mode_type: str


class ModesResult(BaseModel):
    modes: list[RoomMode]
    risk_frequencies: list[float]


class ImageSourceData(BaseModel):
    x: float
    y: float
    z: float
    order: int
    attenuation: float


class SimulationResponse(BaseModel):
    rir: RIRResult
    rt60: RT60Result
    modes: ModesResult
    image_sources: list[ImageSourceData]
