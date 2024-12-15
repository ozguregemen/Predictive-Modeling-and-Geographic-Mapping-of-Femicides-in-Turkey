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
compare.string('Name', 'Name', method='jarowinkler', threshold=0.85, label='Name')
compare.string('City', 'City', method='levenshtein', threshold=0.8, label='City')
compare.string('Date', 'Date', method='levenshtein', threshold=0.8, label='Date')
compare.numeric('Age', 'Age', method='gauss', offset=2.0, label='Age')  # Yaş toleransı

# Benzerlik hesaplama ve eşleşme seçimi
features = compare.compute(pairs, df)
matches = features[features.sum(axis=1) >= 3].index

# def is_other_columns_matching(row1, row2, threshold=0.8, first_name_similarity_threshold=0.85, surname_similarity_threshold=0.7, strict_difference_threshold=0.5, max_age_difference=15):
#     """
#     Diğer sütunlar arasında uyumu kontrol eder (City, Date, Reason, Relation with murderer).
#     İsim ve soyadı uyumunu kontrol eder, aile bağını dikkate alır ve eksik eşleşmeleri yakalar.
#     """
#     from Levenshtein import ratio as string_similarity

#     def extract_name_parts(full_name):
#         """Tam isimden ilk isim ve soyadı çıkarır."""
#         parts = full_name.split()
#         first_name = parts[0] if parts else ""
#         last_name = parts[-1] if len(parts) > 1 else ""
#         return first_name, last_name

#     def parse_age(age):
#         """Yaş değerini sayısal bir tipe çevirir."""
#         try:
#             return int(age)
#         except (ValueError, TypeError):
#             return None

#     # İsim ve soyadı ayrıştır
#     name1_first, name1_last = extract_name_parts(row1["Name"])
#     name2_first, name2_last = extract_name_parts(row2["Name"])

#     score = 0
#     total_checks = 0

#     # Soyadı kontrolü (kısaltmaları dikkate al)
#     surname_similarity = string_similarity(name1_last, name2_last)
#     if surname_similarity >= surname_similarity_threshold:
#         score += 1
#     total_checks += 1

#     # İlk isim kontrolü
#     first_name_similarity = string_similarity(name1_first, name2_first)
#     if first_name_similarity >= first_name_similarity_threshold:
#         score += 1
#     total_checks += 1

#     # Eğer isimlerin ilk kelimeleri çok farklıysa eşleşmeyi reddet
#     if first_name_similarity < strict_difference_threshold and surname_similarity < 0.8:
#         return False

#     # Kardeş veya farklı bireylerin ayrımı
#     if first_name_similarity < 0.5 and surname_similarity >= 0.8:
#         return False

#     # Yaş farkı kontrolü
#     age1 = parse_age(row1.get("Age"))
#     age2 = parse_age(row2.get("Age"))
#     if age1 is not None and age2 is not None:
#         if abs(age1 - age2) > max_age_difference:
#             return False

#     # Diğer sütunları kontrol et
#     for col in ['City', 'Date', 'Reason', 'Relation with murderer']:
#         if string_similarity(str(row1[col]), str(row2[col])) >= threshold:
#             score += 1
#         total_checks += 1

#     # Eksik eşleşmeler için toleranslı eşik
#     if surname_similarity >= 0.6 and first_name_similarity < strict_difference_threshold:
#         if any([string_similarity(str(row1[col]), str(row2[col])) >= 0.8 for col in ['Date', 'Reason']]):
#             score += 1
#         total_checks += 1


#     # Uyum oranını hesapla
#     return score / total_checks >= 0.75  # %75 eşleşme oranı gerekiyorsa
def is_other_columns_matching(row1, row2, threshold=0.8, first_name_similarity_threshold=0.85, surname_similarity_threshold=0.7, strict_difference_threshold=0.5, max_age_difference=15):
    """
    Diğer sütunlar arasında uyumu kontrol eder (City, Date, Reason, Relation with murderer).
    İsim ve soyadı uyumunu kontrol eder, aile bağını dikkate alır ve eksik eşleşmeleri yakalar.
    """
    from Levenshtein import ratio as string_similarity

    def extract_name_parts(full_name):
        """Tam isimden ilk isim ve soyadı çıkarır."""
        parts = full_name.split()
        first_name = parts[0] if parts else ""
        last_name = parts[-1] if len(parts) > 1 else ""
        return first_name, last_name

    def parse_age(age):
        """Yaş değerini sayısal bir tipe çevirir."""
        try:
            return int(age)
        except (ValueError, TypeError):
            return None

    # İsim ve soyadı ayrıştır
    name1_first, name1_last = extract_name_parts(row1["Name"])
    name2_first, name2_last = extract_name_parts(row2["Name"])

    score = 0
    total_checks = 0

    # Soyadı kontrolü (kısaltmaları dikkate al)
    surname_similarity = string_similarity(name1_last, name2_last)
    if surname_similarity >= surname_similarity_threshold:
        score += 1
    total_checks += 1

    # İlk isim kontrolü
    first_name_similarity = string_similarity(name1_first, name2_first)
    if first_name_similarity >= first_name_similarity_threshold:
        score += 1
    total_checks += 1

    # Eğer isimlerin ilk kelimeleri çok farklıysa eşleşmeyi reddet
    if first_name_similarity < strict_difference_threshold and surname_similarity < 0.8:
        return False

    # Kardeş veya farklı bireylerin ayrımı
    if surname_similarity >= 0.8 and first_name_similarity < 0.5:
        return False

    # Yaş farkı kontrolü
    age1 = parse_age(row1.get("Age"))
    age2 = parse_age(row2.get("Age"))
    if age1 is not None and age2 is not None:
        if abs(age1 - age2) > max_age_difference:
            return False

    # Tarih kontrolü
    if row1["Date"] != row2["Date"]:
        return False

    # Diğer sütunları kontrol et
    for col in ['City', 'Reason', 'Relation with murderer']:
        if string_similarity(str(row1[col]), str(row2[col])) >= threshold:
            score += 1
        total_checks += 1

    # Eksik eşleşmeler için toleranslı eşik
    if surname_similarity >= 0.6 and first_name_similarity < strict_difference_threshold:
        if any([string_similarity(str(row1[col]), str(row2[col])) >= 0.8 for col in ['Date', 'Reason']]):
            score += 1
            total_checks += 1

    # Uyum oranını hesapla
    return score / total_checks >= 0.75  # %75 eşleşme oranı gerekiyorsa




def merge_records(df, matches, log_path=r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\merge_log.txt"):
    merged_indices = set()
    logs = []
    debug_logs = []

    for record1, record2 in matches:
        if record1 in merged_indices or record2 in merged_indices:
            debug_logs.append(f"Skipped: One of the records ({record1}, {record2}) already merged.")
            continue

        if record1 not in df.index or record2 not in df.index:
            debug_logs.append(f"Skipped: One of the records ({record1}, {record2}) does not exist.")
            continue

        debug_logs.append(f"Processing pair: {record1} ({df.loc[record1, 'Name']}) and {record2} ({df.loc[record2, 'Name']})")

        if not is_other_columns_matching(df.loc[record1], df.loc[record2]):
            logs.append(f"Skipped merge due to mismatch in other columns: {record1} ({df.loc[record1, 'Name']}) and {record2} ({df.loc[record2, 'Name']})")
            continue

        for column in df.columns:
            if pd.isna(df.loc[record1, column]) or df.loc[record1, column] in ["Bilinmiyor", None]:
                df.loc[record1, column] = df.loc[record2, column]

        original_name1 = df.loc[record1, 'Name']
        original_name2 = df.loc[record2, 'Name']
        if 'Merged_Info' not in df.columns:
            df['Merged_Info'] = None  # Yeni sütun eklenmesi
        df.loc[record1, 'Merged_Info'] = f"Merged with: {record2} ({original_name2})"


        logs.append(f"Merged: {record1} ({original_name1}) with {record2} ({original_name2})")
        df.drop(record2, inplace=True)
        merged_indices.update([record1, record2])

    with open(log_path, "w", encoding="utf-8") as log_file:
        log_file.write("\n".join(logs))
    with open("debug_log.txt", "w", encoding="utf-8") as debug_file:
        debug_file.write("\n".join(debug_logs))

    return df

# Birleştirilmiş veriyi kaydet
merged_df = merge_records(df, matches)
output_path = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\merged_df_deneme_1.csv"
merged_df.to_csv(output_path, index=False, encoding='utf-8-sig')

print(f"Eşleşen ve birleştirilen veri, '{output_path}' dosyasına kaydedildi.")
