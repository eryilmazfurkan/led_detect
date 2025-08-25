import csv
from pathlib import Path
import datetime

# Sonuçların kaydedileceği dosyanın yolu
RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"
CSV_FILE = RESULTS_DIR / "sweep_data.csv"

# CSV başlıkları
HEADERS = [
    "run_id", "timestamp", "expected_color", "roi_name",
    "active_ratio", "H_med", "S_med", "V_med", "detected_status"
]

def log_hsv_data(run_id, color, roi_result):
    """
    Tek bir ROI'nin test sonucunu CSV dosyasına ekler.
    Dosya yoksa başlıklarla birlikte oluşturur.
    """
    # Yazılacak veriyi hazırla
    stats = roi_result.get("stats") or {}
    row = {
        "run_id": run_id,
        "timestamp": datetime.datetime.now().isoformat(),
        "expected_color": color,
        "roi_name": roi_result.get("roi"),
        "active_ratio": f"{roi_result.get('active_ratio', 0):.4f}",
        "H_med": f"{stats.get('H_med', 0):.1f}",
        "S_med": f"{stats.get('S_med', 0):.1f}",
        "V_med": f"{stats.get('V_med', 0):.1f}",
        "detected_status": roi_result.get("detected")
    }

    # Dosyanın varlığını kontrol et
    RESULTS_DIR.mkdir(exist_ok=True)
    file_exists = CSV_FILE.is_file()

    # Dosyayı 'append' modunda aç ve bir satır yaz
    with open(CSV_FILE, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=HEADERS)
        if not file_exists:
            writer.writeheader()  # Dosya yeniyse başlığı yaz
        writer.writerow(row)