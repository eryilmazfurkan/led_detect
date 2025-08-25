# processing/features.py
from __future__ import annotations
import numpy as np
import cv2

def bgr_to_hsv(img: np.ndarray) -> np.ndarray:
    return cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

def winsorize_clip(channel: np.ndarray, high_pct: float = 95.0) -> np.ndarray:
    # ROI içindeki aşırı parlak hotspot'ları kırp
    hi = np.percentile(channel, high_pct)
    return np.clip(channel, 0, hi).astype(np.uint8)

def roi_stats_hsv(hsv_roi: np.ndarray) -> dict:
    """(Gerektiğinde) tüm ROI üstünden özet istatistik"""
    H = hsv_roi[..., 0].astype(np.float32)
    S = hsv_roi[..., 1].astype(np.float32)
    V = hsv_roi[..., 2].astype(np.float32)
    Vc = winsorize_clip(V, 95.0)
    return {
        "H_med": float(np.median(H)),
        "S_med": float(np.median(S)),
        "V_med": float(np.median(Vc)),
        "active_ratio": None,
    }

def roi_stats_hsv_masked(hsv_roi: np.ndarray, mask: np.ndarray) -> dict:
    """Sadece mask>0 pikseller üzerinde H/S/V medyanlarını al."""
    m = mask > 0
    if not np.any(m):
        return {"H_med": 0.0, "S_med": 0.0, "V_med": 0.0, "active_ratio": None}
    H = hsv_roi[..., 0][m].astype(np.float32)
    S = hsv_roi[..., 1][m].astype(np.float32)
    V = hsv_roi[..., 2][m].astype(np.float32)
    # hotspot etkisini azalt
    Vc = np.clip(V, 0, np.percentile(V, 95)).astype(np.float32)
    return {
        "H_med": float(np.median(H)),
        "S_med": float(np.median(S)),
        "V_med": float(np.median(Vc)),
        "active_ratio": None,
    }