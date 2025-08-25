from __future__ import annotations
import cv2
import threading
import time
from typing import Optional, Tuple
import numpy as np
from config import CAP_INDEX, WIDTH, HEIGHT, FPS, FOURCC_MJPG
from camera.controls import apply_manual_camera_settings 

_lock = threading.Lock()
_camera: Optional[cv2.VideoCapture] = None
_last_frame: Optional[np.ndarray] = None
_running = False

def _open_cam() -> None:
    global _camera
    if _camera is not None and _camera.isOpened():
        return
    
    apply_manual_camera_settings()

    _camera = cv2.VideoCapture(CAP_INDEX)
    _camera.set(cv2.CAP_PROP_FRAME_WIDTH,  WIDTH)
    _camera.set(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)
    _camera.set(cv2.CAP_PROP_FPS, FPS)
    fourcc = cv2.VideoWriter_fourcc(*FOURCC_MJPG)
    _camera.set(cv2.CAP_PROP_FOURCC, fourcc)

def _capture_loop() -> None:
    global _last_frame, _running, _camera
    while _running:
        if _camera is None or not _camera.isOpened():
            try:
                _open_cam()
                print("Kamera (yeniden) açıldı...")
            except Exception as e:
                print(f"Kamera açılamadı: {e}")
                time.sleep(1)
                continue
        
        ok, frame = _camera.read()
        if ok:
            with _lock:
                _last_frame = frame
        else:
            # Kare okunamadığında kısa bir bekleme
            time.sleep(0.02)

def start() -> None:
    global _running, _last_frame
    if _running:
        return
    
    _last_frame = None # Başlatırken eski kareyi temizle
    _running = True
    
    t = threading.Thread(target=_capture_loop, daemon=True)
    t.start()
    print("Kamera yakalama thread'i başlatıldı.")

    # --- YENİ EKLENEN BÖLÜM ---
    # Kameranın ilk kareyi yakalamasını bekle (en fazla 5 saniye)
    print("Kameranın hazırlanması bekleniyor...")
    start_time = time.time()
    while _last_frame is None:
        if time.time() - start_time > 5.0:
            print("❌ HATA: Kamera 5 saniye içinde ilk kareyi üretemedi!")
            # Sorun devam ederse _running'i false yapıp durdurabiliriz.
            # stop() 
            return
        time.sleep(0.1)
    
    print("✅ Kamera hazır ve ilk kare başarıyla alındı.")
    # --- YENİ BÖLÜM SONU ---


def stop() -> None:
    global _running, _camera
    _running = False
    time.sleep(0.1)
    if _camera is not None:
        _camera.release()
        _camera = None
    print("Kamera durduruldu.")

def get_frame() -> Optional[np.ndarray]:
    with _lock:
        if _last_frame is None:
            return None
        return _last_frame.copy()

def get_temporal_median(n: int = 5) -> Optional[np.ndarray]:
    frames = []
    # 5 kareyi daha hızlı toplamaya çalışalım
    for _ in range(max(1, n)):
        f = get_frame()
        if f is not None:
            frames.append(f)
        time.sleep(1/FPS) # FPS'e uygun bekleme
    
    if not frames:
        return None
        
    return np.median(np.stack(frames, axis=0), axis=0).astype(np.uint8)