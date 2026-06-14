from fastapi import APIRouter

from ..models import RoomConfig, SimulationResponse
from ..acoustics.ism import compute_ism
from ..acoustics.rt60 import compute_rt60
from ..acoustics.modes import compute_modes

router = APIRouter(prefix="/api/simulate", tags=["simulation"])


@router.post("/all", response_model=SimulationResponse)
def simulate_all(config: RoomConfig):
    materials = config.materials.model_dump()

    ism_result = compute_ism(
        length=config.length,
        width=config.width,
        height=config.height,
        source=(config.source.x, config.source.y, config.source.z),
        receiver=(config.receiver.x, config.receiver.y, config.receiver.z),
        materials=materials,
        order=config.ism_order,
    )

    rt60_result = compute_rt60(
        length=config.length,
        width=config.width,
        height=config.height,
        materials=materials,
        room_usage=config.room_usage,
    )

    modes_result = compute_modes(
        length=config.length,
        width=config.width,
        height=config.height,
    )

    return {
        "rir": ism_result["rir"],
        "rt60": rt60_result,
        "modes": modes_result,
        "image_sources": ism_result["image_sources"],
    }
