from dataclasses import dataclass
from typing import List
import yaml
from config import ROIS_PATH

@dataclass
class ROI:
    name: str
    x: int
    y: int
    w: int
    h: int

def load_rois() -> List[ROI]:
    try:
        with open(ROIS_PATH, "r", encoding="utf-8") as f:
            raw = yaml.safe_load(f)

        # Hem "liste" hem de {"rois": [...]} formatlarını destekle
        if isinstance(raw, dict) and "rois" in raw:
            raw = raw["rois"]

        if not isinstance(raw, list):
            # Beklenmeyen format -> varsayılan örnek liste dön
            return [
                ROI("LED1", 100, 100, 60, 60),
                ROI("LED2", 200, 100, 60, 60),
                ROI("LED3", 300, 100, 60, 60),
                ROI("LED4", 400, 100, 60, 60),
                ROI("LED5", 100, 200, 60, 60),
                ROI("LED6", 200, 200, 60, 60),
                ROI("LED7", 300, 200, 60, 60),
                ROI("LED8", 400, 200, 60, 60),
            ]

        return [ROI(**r) for r in raw]

    except FileNotFoundError:
        # Dosya yoksa varsayılan örnek ROI'ler
        return [
            ROI("LED1", 100, 100, 60, 60),
            ROI("LED2", 200, 100, 60, 60),
            ROI("LED3", 300, 100, 60, 60),
            ROI("LED4", 400, 100, 60, 60),
            ROI("LED5", 100, 200, 60, 60),
            ROI("LED6", 200, 200, 60, 60),
            ROI("LED7", 300, 200, 60, 60),
            ROI("LED8", 400, 200, 60, 60),
        ]

def save_rois(rois: List[ROI]) -> None:
    data = [r.__dict__ for r in rois]
    with open(ROIS_PATH, "w", encoding="utf-8") as f:
        # DÜZ LİSTE olarak yaz (üstte "rois:" olmadan)
        yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False)