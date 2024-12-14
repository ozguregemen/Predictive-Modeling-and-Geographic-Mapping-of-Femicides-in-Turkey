import csv
import sys
import pandas as pd
import codecs
import recordlinkage
import Levenshtein  # Benzerlik ölçümü için Levenshtein kütüphanesi
# UTF-8 standardını ayarladık.
try:
    sys.stdout.reconfigure(encoding='utf-8')  
except AttributeError:
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

# anitsayaci.csv dosyasını yükle
try:
    csv_path_1 = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\anitsayaci.csv"
    anitsayaci_data_deneme = pd.read_csv(csv_path_1, encoding='utf-8')
    print("Successfully loaded femicide data from anitsayaci.csv")
except Exception as e:
    print(f"Error loading femicide data from anitsayaci.csv: {e}")
    sys.exit(1)

# finalproduct.csv dosyasını yükle
try:
    csv_path_2 = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\finalproduct.csv"
    kadin_c_d_data_deneme = pd.read_csv(csv_path_2, encoding='utf-8')
    print("Successfully loaded femicide data from finalproduct.csv.")
except Exception as e:
    print(f"Error loading femicide data from finalproduct.csv: {e}")
    sys.exit(1)

# Verileri temizleme
for col in anitsayaci_data_deneme.columns:
    anitsayaci_data_deneme[col] = anitsayaci_data_deneme[col].astype(str).str.replace('{None}', '', regex=False).str.strip()

# finalproduct.csv sütun isimlerini düzenle
kadin_c_d_data_deneme = kadin_c_d_data_deneme.rename(columns={
    kadin_c_d_data_deneme.columns[1]: 'Name', 
    kadin_c_d_data_deneme.columns[2]: 'Age',
    kadin_c_d_data_deneme.columns[3]: 'Date',
    kadin_c_d_data_deneme.columns[4]: 'District',
    kadin_c_d_data_deneme.columns[5]: 'City',
    kadin_c_d_data_deneme.columns[6]: 'Relation with murderer',
    kadin_c_d_data_deneme.columns[7]: 'Reason'
})

# Ortak sütunları birleştirme
common_columns = list(set(anitsayaci_data_deneme.columns).intersection(set(kadin_c_d_data_deneme.columns)))
df_deneme = pd.concat([anitsayaci_data_deneme[common_columns], kadin_c_d_data_deneme[common_columns]], ignore_index=True)
df_deneme = df_deneme.drop_duplicates(subset=['Name'])

# İstenilen sütun sırası
desired_column_order = ['Name', 'Age', 'City', 'Date', 'Reason', 'Relation with murderer']
df_deneme = df_deneme[desired_column_order]
df_deneme.to_csv('df_deneme_1.csv', index=False)

# Record linkage işlemleri
file_path = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\df_deneme_1.csv"
df = pd.read_csv(file_path)

# Yaş sütununu sayısal türe dönüştür
df['Age'] = pd.to_numeric(df['Age'], errors='coerce')

# İndeksleme ve eşleştirme
indexer = recordlinkage.Index()
indexer.block('City')  # Şehir bilgisine göre bloklama
pairs = indexer.index(df)

# Eşleşme ölçütlerini tanımlama
compare = recordlinkage.Compare()
compare.string('Name', 'Name', method='jarowinkler', threshold=0.92, label='Name')
compare.exact('City', 'City', label='City')
compare.exact('Date', 'Date', label='Date')
compare.numeric('Age', 'Age', method='gauss', offset=2.0, label='Age')  # Yaş toleransı

# Benzerlik hesaplama ve eşleşme seçimi
features = compare.compute(pairs, df)
matches = features[features.sum(axis=1) >= 3].index

import Levenshtein  # Benzerlik ölçümü için Levenshtein kütüphanesi

def is_name_similar(name1, name2, threshold=0.85):
    """İsimlerin benzer olup olmadığını kontrol et (Levenshtein benzerliği ile)."""
    similarity = Levenshtein.ratio(name1, name2)
    return similarity >= threshold

def are_last_names_similar(last_name1, last_name2, threshold=0.7):
    """
    Soyadların benzer olup olmadığını kontrol eder.
    - Tam eşleşme
    - Biri diğerinin bir alt kümesi olması (örn. "Yağmur" ve "Y.")
    - Levenshtein oranına göre benzerlik
    """

    # Her iki soyadın da boş olmadığından emin olun
    if not last_name1 or not last_name2:
        return False

    # Tam eşleşme durumu
    if last_name1 == last_name2:
        return True

    # Biri diğerinin bir parçasıysa kabul et
    if last_name1 in last_name2 or last_name2 in last_name1:
        return True

    # Harf harf kontrol: İlk harf eşleşmesi + kısaltılmış soyadlar için
    short_name = last_name1 if len(last_name1) < len(last_name2) else last_name2
    long_name = last_name2 if len(last_name1) < len(last_name2) else last_name1

    if len(short_name) <= 2 and short_name[0] == long_name[0]:
        return True

    # Levenshtein oranına göre benzerlik kontrolü
    similarity = Levenshtein.ratio(last_name1, last_name2)
    if similarity >= threshold:
        return True

    return False


def merge_records(df, matches, log_path=r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\merge_log.txt"):
    merged_indices = set()  # Birleştirilen indeksleri izlemek için
    logs = []  # Log bilgilerini tutmak için liste

    def extract_last_name(name):
        """İsimden soyadı çıkar."""
        parts = name.split()
        return parts[-1] if len(parts) > 1 else ""

    def extract_first_name(name):
        """İsimden ilk ismi çıkar."""
        parts = name.split()
        return parts[0] if len(parts) > 1 else name

    for record1, record2 in matches:
        # İndekslerin mevcut olup olmadığını kontrol et
        if record1 not in df.index or record2 not in df.index:
            continue

        # Daha önce birleştirilen kayıtları tekrar birleştirme
        if record1 in merged_indices or record2 in merged_indices:
            continue

        # İsim ve soyad kontrolü
        last_name1 = extract_last_name(df.loc[record1, 'Name'])
        last_name2 = extract_last_name(df.loc[record2, 'Name'])
        first_name1 = extract_first_name(df.loc[record1, 'Name'])
        first_name2 = extract_first_name(df.loc[record2, 'Name'])

        # İsim benzerliği kontrolü
        if not is_name_similar(first_name1, first_name2):
            logs.append(f"Skipped merge due to different first names: {record1} ({df.loc[record1, 'Name']}) and {record2} ({df.loc[record2, 'Name']})")
            continue

        # Soyad benzerliği kontrolü (daha esnek)
        if last_name1 and last_name2:  # Her iki kayıtta da soyadı mevcutsa kontrol et
            if not are_last_names_similar(last_name1, last_name2):
                logs.append(f"Skipped merge due to different last names: {record1} ({df.loc[record1, 'Name']}) and {record2} ({df.loc[record2, 'Name']})")
                continue

        # Yaş farkı kontrolü: Sadece her iki kaydın da yaş bilgisi varsa
        if pd.notna(df.loc[record1, 'Age']) and pd.notna(df.loc[record2, 'Age']):
            age_diff = abs(df.loc[record1, 'Age'] - df.loc[record2, 'Age'])
            if age_diff > 5:
                logs.append(f"Skipped merge due to large age difference: {record1} ({df.loc[record1, 'Name']}) and {record2} ({df.loc[record2, 'Name']})")
                continue

        # Tüm sütunlarda "Bilinmiyor" veya eksik veriyi güncelleme
        for column in df.columns:
            if df.loc[record1, column] in ["Bilinmiyor", "NaN", None] or pd.isna(df.loc[record1, column]):
                df.loc[record1, column] = df.loc[record2, column]

        # İsimleri birleştir
        original_name1 = df.loc[record1, 'Name']
        original_name2 = df.loc[record2, 'Name']
        df.loc[record1, 'Name'] = original_name1 + " / " + original_name2

        # Log kaydı ekle
        logs.append(f"Merged: {record1} ({original_name1}) with {record2} ({original_name2})")

        # Record 2'yi sil
        df.drop(record2, inplace=True)

        # Birleştirilen kayıtları takip et
        merged_indices.update([record1, record2])

    # Log dosyasına yaz
    with open(log_path, "w", encoding="utf-8") as log_file:
        log_file.write("\n".join(logs))

    return df

# Birleştirilmiş veriyi kaydet
merged_df = merge_records(df, matches)
output_path = "merged_df_deneme_1.csv"
merged_df.to_csv(output_path, index=False, encoding='utf-8-sig')
print(f"Eşleşen ve birleştirilen veri, '{output_path}' dosyasına kaydedildi.")
print(f"Birleştirilen kayıt sayısı: {len(matches)}")

# r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\merge_log.txt"