import smbus2 as smbus
import time

# I2C Ayarları
BUS_NUMBER = 6
DEVICE_ADDRESS = 0x20
CONFIG_ADDRESS = 0x03
WRITE_ADDRESS = 0x01

# LED'leri kontrol eden I2C yazmaç değerleri
LED_VALUES = {
    "white": 0xFF,
    "green": 0xB4,
    "red":   0x6D,
    "blue":  0xD9,
    "off":   0xFD,
}

def _setup_bus():
    """I2C bus'ını başlatır ve portları output olarak ayarlar."""
    try:
        bus = smbus.SMBus(BUS_NUMBER)
        bus.write_byte_data(DEVICE_ADDRESS, CONFIG_ADDRESS, 0x00)
        return bus
    except Exception as e:
        print(f"I2C hatası: {e}. Donanım bağlı mı? 'i2cdetect -y {BUS_NUMBER}' komutu ile kontrol edin.")
        return None

def set_led_color(color: str):
    """Belirtilen renkteki LED grubunu yakar."""
    bus = _setup_bus()
    if bus is None:
        return False
        
    value = LED_VALUES.get(color)
    if value is None:
        print(f"Geçersiz renk: {color}")
        return False
        
    try:
        bus.write_byte_data(DEVICE_ADDRESS, WRITE_ADDRESS, value)
        print(f"LED'ler ayarlandı: {color.upper()}")
        return True
    except Exception as e:
        print(f"I2C yazma hatası: {e}")
        return False

def turn_off_all_leds():
    """Tüm LED'leri kapatır."""
    return set_led_color("off")