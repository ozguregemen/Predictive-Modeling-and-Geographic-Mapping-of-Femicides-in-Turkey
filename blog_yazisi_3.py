import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Veri tanımı
updated_table_data_fixed = [
    ["", "Arduino Uno R3", "ESP32-WROOM-32", "STM32 Nucleo", "Orange Pi PC", "Raspberry Pi 3B+"],
    ["Topluluk ve Kaynak Desteği", "Çok güçlü", "Güçlü", "Orta", "Sınırlı", "Çok güçlü"],
    ["Maliyet", "Düşük", "Düşük", "Orta", "Yüksek", "Yüksek"],
    ["İşlem Gücü", "16 MHz (ATmega328P)", "240 MHz (Dual-core)", "84 MHz (Cortex-M4)", "1.6 GHz (Cortex-A7)", "1.2 GHz (Cortex-A53)"],
    ["Hafıza", "2 KB SRAM, 32 KB Flash", "520 KB SRAM, 4 MB Flash", "96 KB SRAM, 512 KB Flash", "1 GB DDR3 RAM", "1 GB LPDDR2 RAM"],
    ["Genişletilebilirlik", "14 GPIO, 6 ADC", "34 GPIO, 18 ADC", "50 GPIO, 16 ADC", "40 GPIO, CSI Kamera", "40 GPIO, USB, HDMI"],
    ["Kullanım Kolaylığı", "Çok kolay", "Orta", "Zor", "Orta", "Kolay"],
    ["Kablosuz Bağlantı", "Yok", "Dahili Wi-Fi ve BT", "Yok", "Yok", "Dahili Wi-Fi ve BT"],
    ["Endüstriyel Kullanım", "Uygun değil", "Uygun", "Çok uygun", "Uygun değil", "Uygun"],
    ["IDE", "Arduino IDE\nPlatformIO", "Arduino IDE\nPlatformIO\nEspressif IDF", "STM32CubeIDE\nArduino IDE\nKeil, PlatformIO", 
     "Geany\nVS Code (Linux)", "Thonny\nVS Code (Linux)"],
    ["Programlama Dilleri", "C/C++", "C/C++, MicroPython", "C/C++, Python", "Python, C/C++", "Python, C/C++, Java"],
    ["Haberleşme Protokolleri", "I2C, SPI, UART", "I2C, SPI, UART, CAN, I2S", "I2C, SPI, UART, USB, CAN, I2S", "I2C, SPI, UART, Ethernet", "I2C, SPI, UART, Ethernet, USB"]
]

# Görselleştirme
fig, ax = plt.subplots(figsize=(16, 10))
ax.set_axis_off()

# Tablo oluşturma
table = ax.table(cellText=updated_table_data_fixed[1:], 
                 colLabels=updated_table_data_fixed[0],
                 loc='center',
                 cellLoc='center',
                 rowLoc='center')

# Stil ayarları
table.auto_set_font_size(False)
table.set_fontsize(12)

for key, cell in table.get_celld().items():
    cell.set_linewidth(1.5)
    cell.set_height(0.1)
    
    # Üst başlık hücreleri
    if key[0] == 0:
        cell.set_facecolor("#1b4f72")
        cell.set_text_props(weight="bold", color="white", fontsize=12)
    # Sol kriter hücreleri
    elif key[1] == 0:
        cell.set_facecolor("#6c3483")
        cell.set_text_props(weight="bold", color="white", fontsize=11.5)
    else:
        cell.set_facecolor("#fdfefe")
        if key[0] % 2 == 0:
            cell.set_facecolor("#eaf2f8")


# Kriterler yazısı (sol alt köşe)
plt.text(0.028, 1.015, "Kriterler", 
         fontsize=12, weight="bold", color="white", transform=ax.transAxes, 
         va="center", ha="center")

# Kart isimleri yazısı (sağ üst köşe)
plt.text(0.125, 1.08, "Kart İsimleri", 
         fontsize=12, weight="bold", color="white", transform=ax.transAxes, 
         va="center", ha="center")

# Başlık ekleme
plt.figtext(0.5, 1.02, "Geliştirme Kartı Karşılaştırma Tablosu", 
            fontsize=20, ha="center", weight="bold", color="#1b2631")

# Boşluk ayarı
plt.subplots_adjust(top=0.88)

# Tabloyu kaydetme
plt.tight_layout()
plt.show()

