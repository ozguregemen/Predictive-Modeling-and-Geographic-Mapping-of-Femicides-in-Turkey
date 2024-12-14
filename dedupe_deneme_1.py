import pandas as pd
import recordlinkage
import sys
import codecs

# UTF-8 standardını ayarladık.
try:
    sys.stdout.reconfigure(encoding='utf-8')  
except AttributeError:
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

# CSV dosyasını oku
file_path = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\df_deneme_1.csv"
df = pd.read_csv(file_path)

# Record Linkage için veri indeksleme
indexer = recordlinkage.Index()
indexer.block('City')  # Şehir bilgisine göre eşleşme yap

pairs = indexer.index(df)

# Eşleşme ölçütlerini tanımla
compare = recordlinkage.Compare()

# İsimler arasında Jaro-Winkler benzerliği
compare.string('Name', 'Name', method='jarowinkler', threshold=0.85, label='Name')

# Şehir ve tarih birebir eşleşmeli
compare.exact('City', 'City', label='City')
compare.exact('Date', 'Date', label='Date')

# Benzerlikleri hesapla
features = compare.compute(pairs, df)

# Yüksek eşleşme skorlarını al
matches = features[features.sum(axis=1) > 1].index

# Eşleşen kayıtları birleştir
def merge_records(df, matches):
    merged_indices = set()  # Birleştirilen indeksleri izlemek için

    for record1, record2 in matches:
        # İndekslerin veri çerçevesinde mevcut olup olmadığını kontrol et
        if record1 not in df.index or record2 not in df.index:
            print(f"Atlanıyor: {record1}, {record2} (İndekslerden biri mevcut değil)")
            continue

        # Daha önce birleştirilen kayıtları tekrar birleştirme
        if record1 in merged_indices or record2 in merged_indices:
            print(f"Atlanıyor: {record1}, {record2} (Daha önce birleştirilmiş)")
            continue

        # Record 1 ve Record 2'yi birleştir
        df.loc[record1, 'Name'] = df.loc[record1, 'Name'] + " / " + df.loc[record2, 'Name']
        df.loc[record1, 'Reason'] = df.loc[record1, 'Reason']  # İlk kaydın nedeni korunur
        df.loc[record1, 'Relation with murderer'] = df.loc[record1, 'Relation with murderer']

        # Record 2'yi sil
        df.drop(record2, inplace=True)

        # Birleştirilen kayıtları takip et
        merged_indices.update([record1, record2])
    
    return df

# Eşleşmeleri işle
merged_df = merge_records(df, matches)

# Birleştirilmiş veriyi kaydet
output_path = "merged_df_deneme_1.csv"
merged_df.to_csv(output_path, index=False, encoding='utf-8-sig')  # Türkçe karakter desteği için encoding eklendi

print(f"Eşleşen ve birleştirilen veri, '{output_path}' dosyasına kaydedildi.")
