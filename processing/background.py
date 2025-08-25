import numpy as np
from camera.capture import get_temporal_median
from config import BACKGROUND_PATH, TEMPORAL_FRAMES

def capture_background() -> dict:
    median = get_temporal_median(TEMPORAL_FRAMES)
    if median is None:
        return {"ok": False, "msg": "Kamera karesi alınamadı."}
    np.savez_compressed(BACKGROUND_PATH, median=median)
    return {"ok": True, "msg": "Background kaydedildi."}

def load_background() -> np.ndarray | None:
    try:
        data = np.load(BACKGROUND_PATH)
        return data["median"]
    except Exception:
        return None