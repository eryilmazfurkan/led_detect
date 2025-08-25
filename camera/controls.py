import subprocess
from config import CAP_INDEX

# /dev/video{CAP_INDEX} formatında kamera cihaz yolunu oluştur
DEVICE = f"/dev/video{CAP_INDEX}"

# Uygulanacak v4l2-ctl komutları listesi
# Komutlar argümanlarına bölünmüş bir liste olarak tutulur
CAMERA_SETTINGS = [
    ["--set-ctrl", "auto_exposure=1"],
    ["--set-ctrl", "white_balance_automatic=0"],
    ["--set-ctrl", "exposure_time_absolute=180"],
    ["--set-ctrl", "white_balance_temperature=4500"],
    ["--set-ctrl", "gain=0"],
]

def apply_manual_camera_settings():
    """
    v4l2-ctl kullanarak tanımlanmış manuel kamera ayarlarını uygular.
    """
    print("\n>>> Manuel kamera ayarları uygulanıyor...")
    try:
        for setting in CAMERA_SETTINGS:
            command = ["v4l2-ctl", "-d", DEVICE] + setting
            # Komutu ekrana yazdırarak ne yapıldığını göster
            print(f"    Çalıştırılıyor: {' '.join(command)}")

            # Komutu çalıştır
            result = subprocess.run(command, capture_output=True, text=True, check=True)

        print("✅ Manuel kamera ayarları başarıyla uygulandı.\n")
        return True

    except FileNotFoundError:
        print("❌ HATA: 'v4l2-ctl' komutu bulunamadı.")
        print("   Lütfen 'sudo apt-get install v4l-utils' komutu ile kurun.")
        return False
    except subprocess.CalledProcessError as e:
        print(f"❌ HATA: Bir kamera ayarı uygulanırken hata oluştu.")
        print(f"   Komut: {e.cmd}")
        print(f"   Hata Mesajı: {e.stderr}")
        return False