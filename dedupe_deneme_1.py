import sys
sys.path.append("C:\Users\ozgur\Desktop\dedupe\dedupe-3.0.3")  # Klasör yolunu doğru şekilde girin
import dedupe
import pandas as pd

# Örnek veri
data = [
    {'Name': 'Zeynep K.', 'City': 'İstanbul', 'Date': '25/11/2019'},
    {'Name': 'Zeynep Kurt', 'City': 'İstanbul', 'Date': '25/11/2019'},
    {'Name': 'Ali Yılmaz', 'City': 'Ankara', 'Date': '20/11/2019'},
    {'Name': 'A. Yılmaz', 'City': 'Ankara', 'Date': '20/11/2019'},
    {'Name': 'Fatma Ç.', 'City': 'İzmir', 'Date': '18/11/2019'},
    {'Name': 'Fatma Çelik', 'City': 'İzmir', 'Date': '18/11/2019'},
]

df = pd.DataFrame(data)

# Deduplication için uygun formata dönüştürme
data_dict = {i: row for i, row in enumerate(data)}

# Deduper'ı tanımlama
fields = [
    {'field': 'Name', 'type': 'String'},
    {'field': 'City', 'type': 'String'},
    {'field': 'Date', 'type': 'String'},
]

deduper = dedupe.Dedupe(fields)

# Eğitim
print("Lütfen eğitim verilerini sağlayın...")
deduper.sample(data_dict, 10)
dedupe.consoleLabel(deduper)

# Modeli eğit
deduper.train()

# Threshold belirleyerek benzer kayıtları grupla
threshold = deduper.threshold(data_dict, recall_weight=1)
clusters = deduper.match(data_dict, threshold)

# Sonuçları gör
print("\nBenzer Kayıtlar:")
for cluster_id, (record_ids, scores) in enumerate(clusters):
    print(f"Grup {cluster_id + 1}:")
    for record_id, score in zip(record_ids, scores):
        print(f"  {data_dict[record_id]} (Benzerlik Skoru: {score:.2f})")
