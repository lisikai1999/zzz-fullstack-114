import numpy as np
from itertools import product

SPEED_OF_SOUND = 343.0
SAMPLE_RATE = 48000


def compute_ism(
    length: float,
    width: float,
    height: float,
    source: tuple[float, float, float],
    receiver: tuple[float, float, float],
    materials: dict,
    order: int = 2,
    freq_band: str = "1000",
) -> dict:
    source = np.array(source)
    receiver = np.array(receiver)

    R = _get_reflection_coeffs(materials, freq_band)

    image_sources = []
    image_attenuations = []
    image_orders = []

    for n_order in range(0, order + 1):
        if n_order == 0:
            image_sources.append(source.copy())
            image_attenuations.append(1.0)
            image_orders.append(0)
            continue

        for combo in product(range(-n_order, n_order + 1), repeat=3):
            nx, ny, nz = combo
            if max(abs(nx), abs(ny), abs(nz)) != n_order:
                continue

            img_pos = np.array([
                _mirror_coord(source[0], length, nx),
                _mirror_coord(source[1], width, ny),
                _mirror_coord(source[2], height, nz),
            ])

            atten = _compute_wall_attenuation(nx, ny, nz, R)

            image_sources.append(img_pos)
            image_attenuations.append(atten)
            image_orders.append(n_order)

    image_sources = np.array(image_sources)
    image_attenuations = np.array(image_attenuations)

    distances = np.linalg.norm(image_sources - receiver, axis=1)
    distances = np.maximum(distances, 0.01)

    delays = distances / SPEED_OF_SOUND
    amplitudes = image_attenuations / distances

    max_time = float(np.max(delays)) + 0.02
    num_samples = int(max_time * SAMPLE_RATE)
    rir = np.zeros(num_samples)

    sample_indices = np.clip((delays * SAMPLE_RATE).astype(int), 0, num_samples - 1)
    np.add.at(rir, sample_indices, amplitudes)

    rir = rir / (np.max(np.abs(rir)) + 1e-10)

    time_axis = np.arange(num_samples) / SAMPLE_RATE

    image_data = []
    for i in range(len(image_sources)):
        if image_orders[i] == 0:
            continue
        image_data.append({
            "x": float(image_sources[i][0]),
            "y": float(image_sources[i][1]),
            "z": float(image_sources[i][2]),
            "order": int(image_orders[i]),
            "attenuation": float(amplitudes[i]),
        })

    return {
        "rir": {
            "time_axis": time_axis.tolist(),
            "impulse_response": rir.tolist(),
            "sample_rate": SAMPLE_RATE,
        },
        "image_sources": image_data,
    }


def _mirror_coord(pos: float, dim: float, n: int) -> float:
    if n == 0:
        return pos
    if n % 2 == 0:
        return pos + n * dim
    else:
        if n > 0:
            return n * dim + (dim - pos)
        else:
            return n * dim - pos


def _compute_wall_attenuation(nx: int, ny: int, nz: int, R: dict) -> float:
    """Compute attenuation by counting individual wall reflections independently."""
    atten = 1.0

    if nx != 0:
        n_neg = abs(nx) // 2 + (1 if nx < 0 else 0)
        n_pos = abs(nx) // 2 + (1 if nx > 0 else 0)
        if abs(nx) % 2 == 0:
            n_neg = abs(nx) // 2
            n_pos = abs(nx) // 2
        else:
            if nx > 0:
                n_pos = (abs(nx) + 1) // 2
                n_neg = abs(nx) // 2
            else:
                n_neg = (abs(nx) + 1) // 2
                n_pos = abs(nx) // 2
        atten *= R["left"] ** n_neg * R["right"] ** n_pos

    if ny != 0:
        if abs(ny) % 2 == 0:
            n_neg = abs(ny) // 2
            n_pos = abs(ny) // 2
        else:
            if ny > 0:
                n_pos = (abs(ny) + 1) // 2
                n_neg = abs(ny) // 2
            else:
                n_neg = (abs(ny) + 1) // 2
                n_pos = abs(ny) // 2
        atten *= R["back"] ** n_neg * R["front"] ** n_pos

    if nz != 0:
        if abs(nz) % 2 == 0:
            n_neg = abs(nz) // 2
            n_pos = abs(nz) // 2
        else:
            if nz > 0:
                n_pos = (abs(nz) + 1) // 2
                n_neg = abs(nz) // 2
            else:
                n_neg = (abs(nz) + 1) // 2
                n_pos = abs(nz) // 2
        atten *= R["floor"] ** n_neg * R["ceiling"] ** n_pos

    return atten


def _get_reflection_coeffs(materials: dict, freq: str) -> dict:
    return {
        "left": np.sqrt(1 - materials["left"].get(freq, 0.1)),
        "right": np.sqrt(1 - materials["right"].get(freq, 0.1)),
        "front": np.sqrt(1 - materials["front"].get(freq, 0.1)),
        "back": np.sqrt(1 - materials["back"].get(freq, 0.1)),
        "floor": np.sqrt(1 - materials["floor"].get(freq, 0.1)),
        "ceiling": np.sqrt(1 - materials["ceiling"].get(freq, 0.1)),
    }
