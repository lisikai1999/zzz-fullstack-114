import numpy as np
import math

FREQ_BANDS = ["125", "250", "500", "1000", "2000", "4000"]

ROOM_USAGE_PRESETS = {
    "recording": {
        "description": "录音棚（人声/乐器录制）",
        "base_by_volume": [(30, 0.25), (50, 0.30), (100, 0.35), (200, 0.40), (9999, 0.50)],
        "band_multipliers": [1.2, 1.1, 1.0, 1.0, 0.95, 0.9],
    },
    "mixing": {
        "description": "混音室/母带室",
        "base_by_volume": [(40, 0.25), (80, 0.30), (150, 0.35), (300, 0.40), (9999, 0.45)],
        "band_multipliers": [1.15, 1.05, 1.0, 1.0, 1.0, 0.95],
    },
    "broadcast": {
        "description": "播音/配音室",
        "base_by_volume": [(20, 0.20), (40, 0.25), (80, 0.30), (150, 0.35), (9999, 0.40)],
        "band_multipliers": [1.1, 1.05, 1.0, 1.0, 0.9, 0.85],
    },
    "music": {
        "description": "音乐排练/小型演奏厅",
        "base_by_volume": [(80, 0.6), (150, 0.8), (300, 1.0), (600, 1.2), (9999, 1.5)],
        "band_multipliers": [1.3, 1.15, 1.0, 1.0, 0.9, 0.8],
    },
    "theater": {
        "description": "剧场/报告厅",
        "base_by_volume": [(200, 0.6), (500, 0.8), (1000, 1.0), (3000, 1.2), (9999, 1.5)],
        "band_multipliers": [1.25, 1.1, 1.0, 1.0, 0.9, 0.85],
    },
}


def compute_rt60(length: float, width: float, height: float, materials: dict,
                 room_usage: str = "recording") -> dict:
    V = length * width * height

    S_floor = length * width
    S_ceiling = length * width
    S_front = length * height
    S_back = length * height
    S_left = width * height
    S_right = width * height
    S_total = 2 * (S_floor + S_front + S_left)

    surfaces = [
        ("floor", S_floor),
        ("ceiling", S_ceiling),
        ("front", S_front),
        ("back", S_back),
        ("left", S_left),
        ("right", S_right),
    ]

    sabine_vals = []
    eyring_vals = []
    recommended_vals = []

    rec_rt60_per_band = _recommended_rt60_per_band(V, room_usage)

    for i, freq in enumerate(FREQ_BANDS):
        A = 0.0
        for wall_name, area in surfaces:
            alpha = materials[wall_name].get(freq, 0.1)
            A += alpha * area

        alpha_avg = A / S_total

        rt60_sabine = 0.161 * V / max(A, 1e-6)

        if alpha_avg >= 1.0:
            rt60_eyring = 0.0
        else:
            rt60_eyring = 0.161 * V / (-S_total * math.log(1 - alpha_avg))

        sabine_vals.append(round(rt60_sabine, 3))
        eyring_vals.append(round(rt60_eyring, 3))
        recommended_vals.append(rec_rt60_per_band[i])

    return {
        "frequencies": FREQ_BANDS,
        "sabine": sabine_vals,
        "eyring": eyring_vals,
        "recommended": recommended_vals,
    }


def _recommended_rt60_per_band(volume: float, room_usage: str) -> list[float]:
    """
    Per-band RT60 targets based on room usage classification and volume.
    References:
    - EBU Tech 3276 (listening rooms)
    - ITU-R BS.1116 (critical listening)
    - DIN 18041 (room acoustics for speech/music)
    """
    preset = ROOM_USAGE_PRESETS.get(room_usage, ROOM_USAGE_PRESETS["recording"])

    base = preset["base_by_volume"][-1][1]
    for max_vol, val in preset["base_by_volume"]:
        if volume <= max_vol:
            base = val
            break

    return [round(base * m, 2) for m in preset["band_multipliers"]]
