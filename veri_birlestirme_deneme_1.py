import csv
import sys
import pandas as pd
import codecs
import recordlinkage

# UTF-8 standardını ayarladık.
try:
    sys.stdout.reconfigure(encoding='utf-8')  
except AttributeError:
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

# listedeneme_1.csv dosyasını yükle
try:
    csv_path_1 = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\listedeneme_1.csv"
    anitsayaci_data_deneme = pd.read_csv(csv_path_1, encoding='utf-8')
    print("Successfully loaded femicide data from listedeneme_1.csv.")
except Exception as e:
    print(f"Error loading femicide data from listedeneme_1.csv: {e}")
    sys.exit(1)

# listedeneme_2.csv dosyasını yükle
try:
    csv_path_2 = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\listedeneme_2.csv"
    kadin_c_d_data_deneme = pd.read_csv(csv_path_2, encoding='utf-8')
    print("Successfully loaded femicide data from listedeneme_2.csv.")
except Exception as e:
    print(f"Error loading femicide data from listedeneme_2.csv: {e}")
    sys.exit(1)

# listedeneme_1.csv içerisindeki tüm sütunlarda temizleme yap
for col in anitsayaci_data_deneme.columns:
    anitsayaci_data_deneme[col] = anitsayaci_data_deneme[col].astype(str)
    anitsayaci_data_deneme[col] = anitsayaci_data_deneme[col].str.replace('{None}', '', regex=False)
    anitsayaci_data_deneme[col] = anitsayaci_data_deneme[col].str.replace("{'", "", regex=False)
    anitsayaci_data_deneme[col] = anitsayaci_data_deneme[col].str.replace("'}", "", regex=False)
    anitsayaci_data_deneme[col] = anitsayaci_data_deneme[col].str.strip()

# listedeneme_2.csv dosyasının sütun isimlerini düzenle
kadin_c_d_data_deneme = kadin_c_d_data_deneme.rename(columns={
    kadin_c_d_data_deneme.columns[1]: 'Name', 
    kadin_c_d_data_deneme.columns[2]: 'Age',
    kadin_c_d_data_deneme.columns[3]: 'Date',
    kadin_c_d_data_deneme.columns[4]: 'District',
    kadin_c_d_data_deneme.columns[5]: 'City',
    kadin_c_d_data_deneme.columns[6]: 'Relation with murderer',
    kadin_c_d_data_deneme.columns[7]: 'Reason'
})

# Ortak sütunları belirle
common_columns = list(set(anitsayaci_data_deneme.columns).intersection(set(kadin_c_d_data_deneme.columns)))

# Sadece ortak sütunları kullanarak birleştirme yap
df_deneme = pd.concat([
    anitsayaci_data_deneme[common_columns], 
    kadin_c_d_data_deneme[common_columns]
], ignore_index=True)

# Duplicate isimleri kaldır
df_deneme = df_deneme.drop_duplicates(subset=['Name'])
# Birleştirilmiş DataFrame'i kaydet
df_deneme.to_csv('df_deneme_1.csv', index=False)
# df_deneme_1.csv dosyasını oku
df_deneme = pd.read_csv('df_deneme_1.csv')
# Tüm sütunları boş olan satırları sil
df_deneme = df_deneme.dropna(how='all')
# İstenilen sütun sırasını belirle
desired_column_order = ['Name', 'Age', 'City', 'Date', 'Reason', 'Relation with murderer']
# Sütun sırasını değiştir
df_deneme = df_deneme[desired_column_order]
# Güncellenmiş DataFrame'i tekrar kaydet
df_deneme.to_csv('df_deneme_1.csv', index=False)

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
print(f"Birleştirilen kayıt sayısı: {len(matches)}")