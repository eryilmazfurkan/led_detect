"""
from flask import Blueprint, Response, render_template, jsonify, request
import time
import cv2
import numpy as np

from hardware.led_controller import set_led_color, turn_off_all_leds
from processing.pipeline import run_group
from camera.capture import get_frame
from utils.csv_logger import log_hsv_data
from processing.roi import load_rois # YENİ IMPORT

web_bp = Blueprint("web", __name__, template_folder="templates")

@web_bp.get("/")
def validator_view():
    return render_template("validator.html")

# --- BU FONKSİYON GÜNCELLENDİ ---
@web_bp.get("/camera_feed")
def camera_feed():
    frame = get_frame()
    
    if frame is None:
        frame = np.ones((480, 640, 3), dtype=np.uint8) * 100
        # Hata durumunda bile metin ekleyelim
        cv2.putText(frame, "Kamera GORUNTUSU YOK", (50, 240), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    
    # Üzerinde çizim yapmak için görüntünün bir kopyasını oluştur
    vis = frame.copy()
    
    # --- YENİ EKLENEN BÖLÜM: ROI'leri Çizme ---
    # rois.yaml dosyasından ROI listesini yükle
    rois = load_rois()
    
    # Her bir ROI için döngüye gir
    for roi in rois:
        # Kutuyu çiz (sarı renkte, 2 piksel kalınlığında)
        cv2.rectangle(vis, (roi.x, roi.y), (roi.x + roi.w, roi.y + roi.h), (0, 255, 255), 2)
        
        # ROI ismini kutunun hemen üzerine yaz
        cv2.putText(vis, roi.name, (roi.x, max(0, roi.y - 10)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
    # --- YENİ BÖLÜM SONU ---

    # İşlenmiş görüntüyü (vis) JPEG formatına çevir
    ok, buffer = cv2.imencode(".jpg", vis, [cv2.IMWRITE_JPEG_QUALITY, 80])
    if not ok:
        return Response(b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + bytearray() + b'\r\n')

    return Response(buffer.tobytes(), mimetype='image/jpeg')
# --- GÜNCELLENEN FONKSİYONUN SONU ---

@web_bp.post("/api/run_validation_test")
def api_run_validation_test():
    response_data, status_code = run_single_test_cycle(log_to_csv=False)
    return response_data, status_code

@web_bp.post("/api/run_sweep_test")
def api_run_sweep_test():
    try:
        repeat_count = int(request.json.get('repeats', 50))
    except (ValueError, TypeError):
        repeat_count = 50

    print(f"\n>>> {repeat_count} TEKRARLI TARAMA TESTİ BAŞLATILDI <<<\n")

    for i in range(1, repeat_count + 1):
        print(f"--- Döngü Numarası: {i}/{repeat_count} ---")
        response, status_code = run_single_test_cycle(log_to_csv=True, run_id=i)
        if status_code != 200:
            turn_off_all_leds()
            return response, status_code
        time.sleep(1) 

    print("\n>>> TARAMA TESTİ BAŞARIYLA TAMAMLANDI <<<\n")
    return jsonify({"ok": True, "message": f"{repeat_count} tekrarlı test tamamlandı. Veriler 'results/sweep_data.csv' dosyasına kaydedildi."})

def run_single_test_cycle(log_to_csv=False, run_id=1):
    test_sequence = ["white", "green", "red", "blue"]
    full_results = {}

    for color in test_sequence:
        if not set_led_color(color):
            return jsonify({"ok": False, "msg": f"{color} LED'leri yakılamadı."}), 500
        time.sleep(0.5)
        
        result = run_group(color=color)
        full_results[color] = result

        if not result.get("ok"):
            turn_off_all_leds()
            return jsonify(result), 400

        if log_to_csv:
            for roi_result in result.get("results", []):
                log_hsv_data(run_id, color, roi_result)

    turn_off_all_leds()
    
    return jsonify({"ok": True, "results": full_results}), 200
"""

from flask import Blueprint, Response, render_template, jsonify, request
import time
import cv2
import numpy as np

from hardware.led_controller import set_led_color, turn_off_all_leds
from processing.pipeline import run_group
from camera.capture import get_frame
from utils.csv_logger import log_hsv_data
from processing.roi import load_rois, save_rois, ROI # save_rois ve ROI import edildi

web_bp = Blueprint("web", __name__, template_folder="templates")

@web_bp.get("/")
def validator_view():
    return render_template("validator.html")

# --- YENİ EKLENEN FONKSİYON ---
@web_bp.get("/editor")
def editor_view():
    """ROI Editör sayfasını sunar."""
    return render_template("editor.html")
# --- YENİ FONKSİYON SONU ---

@web_bp.get("/camera_feed")
def camera_feed():
    frame = get_frame()
    if frame is None:
        frame = np.ones((480, 640, 3), dtype=np.uint8) * 100
        cv2.putText(frame, "Kamera GORUNTUSU YOK", (50, 240), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

    vis = frame.copy()
    # Not: Editör sayfasında kutuları JavaScript çizdiği için burada tekrar çizmeye gerek yok.
    # İstenirse, sadece validator sayfasında çizmek için bir kontrol eklenebilir.
    rois = load_rois()
    for roi in rois:
        cv2.rectangle(vis, (roi.x, roi.y), (roi.x + roi.w, roi.y + roi.h), (0, 255, 255), 2)
        cv2.putText(vis, roi.name, (roi.x, max(0, roi.y - 10)), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

    ok, buffer = cv2.imencode(".jpg", vis, [cv2.IMWRITE_JPEG_QUALITY, 80])
    if not ok:
        return Response(b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + bytearray() + b'\r\n')
    return Response(buffer.tobytes(), mimetype='image/jpeg')

# --- YENİ EKLENEN API ENDPOINT'LERİ ---
@web_bp.get("/api/rois")
def api_get_rois():
    """Mevcut ROI'leri JSON formatında döndürür."""
    rois = load_rois()
    # Dataclass nesnelerini sözlüğe çevirerek gönder
    payload = [r.__dict__ for r in rois]
    return jsonify({"ok": True, "rois": payload})

@web_bp.post("/api/rois")
def api_set_rois():
    """Arayüzden gelen yeni ROI listesini kaydeder."""
    data = request.get_json()
    if not data or "rois" not in data:
        return jsonify({"ok": False, "msg": "Geçersiz veri."}), 400

    try:
        # Gelen sözlük listesini ROI nesnelerine çevir
        rois_to_save = [ROI(**r) for r in data["rois"]]
        save_rois(rois_to_save)
        return jsonify({"ok": True, "count": len(rois_to_save)})
    except Exception as e:
        return jsonify({"ok": False, "msg": str(e)}), 500
# --- YENİ API ENDPOINT'LERİ SONU ---

@web_bp.post("/api/run_validation_test")
# ... (bu kısımdan sonrası aynı kalabilir) ...
def api_run_validation_test():
    response_data, status_code = run_single_test_cycle(log_to_csv=False)
    return response_data, status_code

@web_bp.post("/api/run_sweep_test")
def api_run_sweep_test():
    try:
        repeat_count = int(request.json.get('repeats', 50))
    except (ValueError, TypeError):
        repeat_count = 50
    print(f"\n>>> {repeat_count} TEKRARLI TARAMA TESTİ BAŞLATILDI <<<\n")
    for i in range(1, repeat_count + 1):
        print(f"--- Döngü Numarası: {i}/{repeat_count} ---")
        response, status_code = run_single_test_cycle(log_to_csv=True, run_id=i)
        if status_code != 200:
            turn_off_all_leds()
            return response, status_code
        time.sleep(1) 
    print("\n>>> TARAMA TESTİ BAŞARIYLA TAMAMLANDI <<<\n")
    return jsonify({"ok": True, "message": f"{repeat_count} tekrarlı test tamamlandı. Veriler 'results/sweep_data.csv' dosyasına kaydedildi."})

def run_single_test_cycle(log_to_csv=False, run_id=1):
    test_sequence = ["white", "green", "red", "blue"]
    full_results = {}
    for color in test_sequence:
        if not set_led_color(color):
            return jsonify({"ok": False, "msg": f"{color} LED'leri yakılamadı."}), 500
        time.sleep(0.5)
        result = run_group(color=color)
        full_results[color] = result
        if not result.get("ok"):
            turn_off_all_leds()
            return jsonify(result), 400
        if log_to_csv:
            for roi_result in result.get("results", []):
                log_hsv_data(run_id, color, roi_result)
    turn_off_all_leds()
    return jsonify({"ok": True, "results": full_results}), 200