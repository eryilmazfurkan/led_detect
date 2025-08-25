from dataclasses import dataclass

# ---------- Kamera ----------
CAP_INDEX = 0
WIDTH, HEIGHT = 2592, 1944  # istersen 1920x1080
FPS = 10
FOURCC_MJPG = "MJPG"

# ---------- Pipeline ----------
TEMPORAL_FRAMES = 5     # medyan kaç kare üzerinden
DIFF_THRESHOLD = 10     # background fark eşiği (0-255)
MIN_ACTIVE_RATIO = 0.01 # ROI içinde aktif piksel oranı alt sınır

# ---------- Renk eşikleri (HSV) ----------
# Not: H: 0..179 (OpenCV), S:0..255, V:0..255
# BU EŞİKLER SİZİN KAMERANIZIN GERÇEK VERİLERİNE GÖRE AYARLANMIŞTIR.
HSV_THRESHOLDS = {
    # Kameranız kırmızıyı mavi tonlarında (H~105) gördüğü için aralığı buraya taşıdık.
    "red":   {"H": (95, 115), "S": (80, 255), "V": (20, 255)},

    # Yeşil zaten doğru çalışıyordu, aynı kaldı.
    "green": {"H": (60, 90), "S": (60, 255),  "V": (20, 255)},

    # Kameranız maviyi kırmızı tonunda (H=0) gördüğü için kırmızı aralığını buraya tanımladık.
    "blue":  {"H1": (0, 10), "H2": (170, 179), "S": (80, 255), "V": (20, 255)},
    
    # Beyaz ışığınız renkli ve sönük göründüğü için kuralları esnettik.
    "white": {"S": (0, 115),   "V": (50, 255)},
}

DATA_DIR = "data"
ROIS_PATH = f"{DATA_DIR}/rois.yaml"
BACKGROUND_PATH = f"{DATA_DIR}/background.npz"