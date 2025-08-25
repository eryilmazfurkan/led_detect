import cv2
import time
from config import CAP_INDEX, WIDTH, HEIGHT

print("Kamera test betiği başlatıldı...")
print(f"Kullanılacak Kamera İndeksi (config.py'den): {CAP_INDEX}")
print(f"İstenen Çözünürlük: {WIDTH}x{HEIGHT}")

# Kamerayı açmayı dene
cap = cv2.VideoCapture(CAP_INDEX)

if not cap.isOpened():
    print(f"❌ HATA: Kamera indeksi {CAP_INDEX} açılamadı!")
    print("💡 Öneri: config.py dosyasındaki CAP_INDEX değerini 1, 2 gibi farklı değerlerle değiştirmeyi deneyin.")
    exit()

print(f"✅ Kamera {CAP_INDEX} başarıyla açıldı.")

# Kamera özelliklerini ayarla (orijinal koddaki gibi)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)

print("Kameradan bir kare okunuyor...")
# Kameranın kendine gelmesi için küçük bir bekleme
time.sleep(1) 

# Bir kare oku
ret, frame = cap.read()

if not ret or frame is None:
    print("❌ HATA: Kamera açık olmasına rağmen kare okunamadı!")
    print("💡 Öneri: Kameranın USB bağlantısını kontrol edin veya başka bir programın kamerayı kullanmadığından emin olun.")
else:
    # Başarılı kare okuma
    h, w, _ = frame.shape
    print(f"✅ Kare başarıyla okundu! Görüntü boyutu: {w}x{h}")
    # Test için görüntüyü kaydet
    cv2.imwrite("camera_test_output.jpg", frame)
    print("📸 Görüntü 'camera_test_output.jpg' olarak kaydedildi. Lütfen dosyayı kontrol edin.")

# Kamerayı serbest bırak
cap.release()
print("Kamera serbest bırakıldı.")