import sys
from camera.capture import start, stop
from processing.background import capture_background

def main():
    """
    Kamerayı başlatır, arka plan görüntüsünü yakalar ve kaydeder.
    """
    print("Kamera başlatılıyor...")
    # Web arayüzü olmadan kamerayı manuel başlatıyoruz
    start()

    print("\n>>> ÖNEMLİ: Lütfen tüm LED'lerin sönük olduğundan emin olun! <<<")
    input("Hazır olduğunuzda Enter tuşuna basın...")

    print("Arka plan yakalanıyor ve kaydediliyor...")
    result = capture_background()

    if result.get("ok"):
        print(f"✅ Başarılı: {result.get('msg')}")
        print(f"Artık 'data/background.npz' dosyası oluşturuldu.")
    else:
        print(f"❌ Hata: {result.get('msg')}")

    # Kamerayı kapat
    stop()
    sys.exit(0)

if __name__ == "__main__":
    main()