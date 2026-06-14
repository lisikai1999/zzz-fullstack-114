import numpy as np
import math

SPEED_OF_SOUND = 343.0


def compute_modes(length: float, width: float, height: float, max_freq: float = 500.0) -> dict:
    max_n = 20
    modes = []
    V = length * width * height

    for nx in range(0, max_n):
        for ny in range(0, max_n):
            for nz in range(0, max_n):
                if nx == 0 and ny == 0 and nz == 0:
                    continue
                f = (SPEED_OF_SOUND / 2.0) * math.sqrt(
                    (nx / length) ** 2 + (ny / width) ** 2 + (nz / height) ** 2
                )
                if f > max_freq:
                    continue

                nonzero = (nx > 0) + (ny > 0) + (nz > 0)
                if nonzero == 1:
                    mode_type = "axial"
                elif nonzero == 2:
                    mode_type = "tangential"
                else:
                    mode_type = "oblique"

                modes.append({
                    "frequency": round(f, 2),
                    "nx": nx,
                    "ny": ny,
                    "nz": nz,
                    "mode_type": mode_type,
                })

    modes.sort(key=lambda m: m["frequency"])

    # Schroeder frequency: above this, individual modes are too dense to matter
    schroeder = 2000 * math.sqrt(0.5 / max(V, 1))
    risk_frequencies = _detect_risk_frequencies(modes, schroeder)

    return {
        "modes": modes,
        "risk_frequencies": risk_frequencies,
    }


def _detect_risk_frequencies(modes: list[dict], schroeder_freq: float) -> list[float]:
    """
    Detect problematic frequency clusters from axial and tangential modes
    below the Schroeder frequency. Above Schroeder, mode density is so high
    that individual modes no longer cause audible coloration.

    Criteria:
    - Axial modes: 2+ within 2% bandwidth triggers risk (strongest coloration)
    - Tangential modes: contribute when combined with axial, or 4+ tangential
      within 2% bandwidth (weaker individually but audible when clustered)
    """
    significant = [m for m in modes
                   if m["mode_type"] in ("axial", "tangential")
                   and m["frequency"] <= schroeder_freq]
    if len(significant) < 2:
        return []

    freqs = np.array([m["frequency"] for m in significant])
    types = [m["mode_type"] for m in significant]
    threshold = 0.02
    risk = set()

    for i in range(len(freqs) - 1):
        cluster_freqs = [freqs[i]]
        cluster_axial = 1 if types[i] == "axial" else 0
        cluster_tangential = 1 if types[i] == "tangential" else 0

        for j in range(i + 1, len(freqs)):
            if (freqs[j] - freqs[i]) / max(freqs[i], 1e-6) <= threshold:
                cluster_freqs.append(freqs[j])
                if types[j] == "axial":
                    cluster_axial += 1
                else:
                    cluster_tangential += 1
            else:
                break

        is_risk = False
        if cluster_axial >= 2:
            is_risk = True
        elif cluster_axial >= 1 and cluster_tangential >= 2:
            is_risk = True
        elif cluster_tangential >= 4:
            is_risk = True

        if is_risk:
            risk.add(round(float(np.mean(cluster_freqs)), 1))

    return sorted(risk)
