# validator_project/processing/pipeline.py

from __future__ import annotations
import numpy as np
import cv2
from typing import List, Dict

from camera.capture import get_temporal_median
from processing.background import load_background
from processing.roi import load_rois, ROI
from processing.features import bgr_to_hsv, roi_stats_hsv_masked
from config import TEMPORAL_FRAMES, DIFF_THRESHOLD, MIN_ACTIVE_RATIO, HSV_THRESHOLDS

def _roi_crop(img: np.ndarray, roi: ROI) -> np.ndarray:
    x, y, w, h = roi.x, roi.y, roi.w, roi.h
    return img[max(0, y):y + h, max(0, x):x + w]

# --- BU FONKSİYON GÜNCELLENDİ ---
def _classify(stats: dict, color: str) -> bool:
    h = stats["H_med"]
    s = stats["S_med"]
    v = stats["V_med"]
    th = HSV_THRESHOLDS.get(color)

    if not th:
        return False

    # Saturation (Doygunluk) ve Value (Parlaklık) kontrolü tüm renkler için ortaktır.
    s_ok = th["S"][0] <= s <= th["S"][1]
    v_ok = th["V"][0] <= v <= th["V"][1]

    if not (s_ok and v_ok):
        return False

    # Hue (Renk Tonu) kontrolünü daha esnek hale getiriyoruz.
    h_ok = False
    if "H" in th:
        # Eğer tek bir 'H' aralığı varsa (örn: green, red)
        h_ok = th["H"][0] <= h <= th["H"][1]
    elif "H1" in th and "H2" in th:
        # Eğer 'H1' ve 'H2' aralıkları varsa (örn: blue)
        h1 = th["H1"]
        h2 = th["H2"]
        h_ok = (h1[0] <= h <= h1[1]) or (h2[0] <= h <= h2[1])
    elif color == "white":
        # Beyaz için H kontrolü gerekmez, S ve V yeterlidir.
        return True

    return h_ok
# --- GÜNCELLENEN FONKSİYONUN SONU ---

def run_group(color: str, frames: int = TEMPORAL_FRAMES) -> Dict:
    assert color in ("red", "green", "blue", "white")
    bg = load_background()
    if bg is None:
        return {"ok": False, "msg": "Önce background kalibrasyonu yapın."}

    cur = get_temporal_median(frames)
    if cur is None:
        return {"ok": False, "msg": "Kamera karesi alınamadı."}

    diff = cv2.absdiff(cur, bg)
    diff_gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)

    rois: List[ROI] = load_rois()
    results = []
    for r in rois:
        diff_roi = _roi_crop(diff_gray, r)
        cur_roi  = _roi_crop(cur, r)

        _, mask = cv2.threshold(diff_roi, DIFF_THRESHOLD, 255, cv2.THRESH_BINARY)
        kernel = np.ones((3, 3), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)

        active_ratio = float((mask > 0).mean()) if mask.size else 0.0
        if active_ratio < MIN_ACTIVE_RATIO:
            results.append({"roi": r.name, "active_ratio": active_ratio, "detected": False, "stats": None})
            continue

        hsv_roi = bgr_to_hsv(cur_roi)
        stats = roi_stats_hsv_masked(hsv_roi, mask)
        stats["active_ratio"] = active_ratio
        detected = _classify(stats, color)

        results.append({
            "roi": r.name,
            "active_ratio": active_ratio,
            "detected": bool(detected),
            "stats": stats
        })

    return {"ok": True, "color": color, "results": results}