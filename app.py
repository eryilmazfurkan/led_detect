from flask import Flask
from web.routes import web_bp
import camera.capture
import atexit
import time

# Otomatik arka plan yakalama için yeni importlar
from hardware.led_controller import turn_off_all_leds
from processing.background import capture_background

# Uygulama kapanırken kameranın düzgünce serbest bırakılmasını garantile
atexit.register(camera.capture.stop)

def create_app() -> Flask:
    app = Flask(__name__)
    app.config["JSON_AS_ASCII"] = False
    app.register_blueprint(web_bp)

    with app.app_context():
        # 1. Kamerayı başlat ve hazır olmasını bekle
        camera.capture.start()
        
        # --- OTOMATİK ARKA PLAN YAKALAMA ---
        # 2. Uygulama başlangıcında otomatik arka plan kalibrasyonu yap
        print("\n" + "="*50)
        print("   Uygulama Başlangıcı: Otomatik Arka Plan Kalibrasyonu")
        print("="*50)
        
        print(">>> Tüm LED'lerin kapalı olduğundan emin olunuyor...")
        turn_off_all_leds()
        
        # LED'lerin fiziksel olarak sönmesi için kısa bir bekleme
        time.sleep(0.5) 
        
        print(">>> Güncel arka plan yakalanıyor...")
        result = capture_background()
        
        if result.get("ok"):
            print(f"✅ Arka plan başarıyla yakalandı ve 'data/background.npz' olarak kaydedildi.")
        else:
            print(f"❌ KRİTİK HATA: Arka plan yakalanamadı! Hata: {result.get('msg')}")
            print("    Lütfen kamera bağlantısını kontrol edip uygulamayı yeniden başlatın.")
        
        print("="*50 + "\n")
        # --- OTOMATİK ARKA PLAN YAKALAMA SONU ---
        
    return app

if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5001, debug=False)