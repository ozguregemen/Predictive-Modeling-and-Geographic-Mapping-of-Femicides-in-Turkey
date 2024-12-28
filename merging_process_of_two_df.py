import csv
import sys
import pandas as pd
import codecs
import recordlinkage
from Levenshtein import ratio as string_similarity
import re
import unicodedata

def normalize_city_name(city):
    """Normalize city names."""
    if not isinstance(city, str) or city.lower() in ["none", "null", "nan", ""]:
        return "Unknown"
    
    city = city.strip("{}").strip("'").strip()
    city = unicodedata.normalize('NFKC', city).title()
    return manual_overrides.get(city.lower(), city)

# Şehir isimlerini normalize eden ve eşleştiren fonksiyon
def apply_normalization(df, column_name='City'):
    """Apply normalization and manual overrides to a DataFrame."""
    df[column_name] = df[column_name].apply(normalize_city_name).map(lambda x: manual_overrides.get(x, x))
    return df

def extract_name_parts(name):
    """
    Name sütunundan isim ve soyisim bilgilerini ayırır.
    """
    parts = name.split()
    if len(parts) > 1:
        first_name = " ".join(parts[:-1])  # Soyisim dışındaki tüm kelimeler
        last_name = parts[-1]  # Son kelime soyisim
    else:
        first_name = parts[0]  # Tek kelime varsa sadece isim olarak kabul edilir
        last_name = ""  # Soyisim yok
    return first_name, last_name

def resolve_last_name(row1, row2):
    """
    Daha uzun karaktere sahip soyisim bilgisini seçer.
    """
    _, last_name1 = extract_name_parts(row1["Name"])
    _, last_name2 = extract_name_parts(row2["Name"])

    if len(last_name1) >= len(last_name2):
        return last_name1
    return last_name2

def process_age_column_anitsayaci(df):
    """
    Yaş sütununda 'Reşit' ve 'Reşit değil' ifadelerini >18 ve <18 ile değiştirir.
    Tam yaş bilgisi varsa bunu korur.
    """
    if 'Age' in df.columns:
        df['Age'] = (
            df['Age']
            .astype(str)
            .apply(lambda x: unicodedata.normalize('NFKC', x))  # Unicode normalizasyonu
            .str.replace(r"[{}\']", '', regex=True)  # Süslü parantez ve kesme işaretlerini kaldır
            .str.strip()  # Fazladan boşlukları kaldır
        )

        # Temizleme sonrası eşleştirme
        def convert_age(value):
            normalized_value = value.lower().strip()
            if normalized_value in ['reşit', 'resit', 'reşi', 'resıt']:
                return '>18'
            elif normalized_value in ['reşit değil', 'resit degil', 'reşi değil', 'resıt degil']:
                return '<18'
            try:
                # Eğer sayısal bir değer varsa direkt döndür
                return int(normalized_value) if normalized_value.isdigit() else float(normalized_value)
            except ValueError:
                return None  # Tanınmayan değerler NaN olarak işaretlenir

        df['Age'] = df['Age'].apply(convert_age)

    return df

def merge_duplicates(df):
    """
    Aynı Name değerine sahip satırları birleştirir.
    Yaş bilgisini numerik olanı tercih ederek birleştirir.
    """
    grouped = df.groupby("Name", as_index=False)

    def merge_rows(group):
        merged_row = group.iloc[0].copy()
        for column in group.columns:
            if column == "Age":
                ages = group['Age'].dropna()
                numeric_ages = ages[ages.apply(lambda x: isinstance(x, (int, float)))]
                if not numeric_ages.empty:
                    merged_row['Age'] = numeric_ages.min()  # Daha küçük olan yaş seçilir
                else:
                    merged_row['Age'] = ages.iloc[0] if not ages.empty else None
            elif column == "City":
                cities = group['City'].dropna()
                preferred_city = cities[cities != "Unknown"].iloc[0] if not cities.empty else "Unknown"
                merged_row['City'] = preferred_city
            elif column != "Name":
                merged_row[column] = group[column].dropna().iloc[0] if pd.isna(merged_row[column]) else merged_row[column]
        return merged_row


    merged_df = grouped.apply(merge_rows, include_groups=False).reset_index(drop=True)

    return merged_df

def should_merge_records(row1, row2, age_tolerance=3, date_tolerance=2):
    """
    İki satırın birleştirilip birleştirilmeyeceğine karar verir.
    """

    # Tarih kontrolü (±2 gün tolerans, DD/MM/YYYY formatı için)
    try:
        date1 = pd.to_datetime(row1["Date"], format="%d/%m/%Y", errors="coerce")
        date2 = pd.to_datetime(row2["Date"], format="%d/%m/%Y", errors="coerce")
        if pd.isnull(date1) or pd.isnull(date2):
            return False  # Eksik tarih varsa eşleşme yok
        date_diff = abs((date1 - date2).days)
        if date_diff > date_tolerance:  # ±2 gün tolerans
            return False
    except Exception:
        return False

    # Şehir kontrolü
    try:
        city1 = normalize_city_name(row1["City"]) if row1["City"] else None
        city2 = normalize_city_name(row2["City"]) if row2["City"] else None
        if city1 and city2:
            if city1 != city2:
                return False
    except Exception:
        pass

    # İsim ve soyisim ayrıştırma
    name1_first, name1_last = extract_name_parts(row1["Name"])
    name2_first, name2_last = extract_name_parts(row2["Name"])

    # İsim benzerliği kontrolü
    first_name_similarity = string_similarity(name1_first, name2_first)
    surname_similarity = string_similarity(name1_last, name2_last)

    # Dinamik eşik kontrolü
    dynamic_threshold = 0.7 + (0.2 * surname_similarity)
    if first_name_similarity < dynamic_threshold:
        return False

    # Kardeş veya farklı bireylerin ayrımı
    if surname_similarity >= 0.8 and first_name_similarity < 0.5:
        return False

    # İsim ve soyisim tamamen aynıysa diğer kriterlere geçilir
    if name1_first == name2_first and name1_last == name2_last:
        pass  # Diğer kriterler değerlendirilir

    # Yaş kontrolü
    try:
        age1 = int(row1["Age"]) if row1["Age"] is not None else None
        age2 = int(row2["Age"]) if row2["Age"] is not None else None
        if age1 is not None and age2 is not None:
            if abs(age1 - age2) > age_tolerance:
                return False
    except (ValueError, TypeError):
        pass

    # Eğer her şey uyumluysa eşleşme yapılabilir
    return True


# def merge_records(df, matches, log_path=r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\df_merge_log.txt"):
#     """
#     Eşleşen kayıtları birleştirir, hataları loglar ve tarih sırasına göre düzenler.
#     """
#     logs = []
#     debug_logs = []
#     merged_indices = set()
#     merged_rows = []

#     for record1, record2 in matches:
#         if record1 in merged_indices or record2 in merged_indices:
#             debug_logs.append(f"Skipped: One of the records ({record1}, {record2}) already merged.")
#             continue

#         if record1 not in df.index or record2 not in df.index:
#             debug_logs.append(f"Skipped: One of the records ({record1}, {record2}) does not exist.")
#             continue

#         debug_logs.append(f"Processing pair: {record1} ({df.loc[record1, 'Name']}) and {record2} ({df.loc[record2, 'Name']})")

#         if not should_merge_records(df.loc[record1], df.loc[record2]):
#             debug_logs.append(f"Records not merged: {record1} ({df.loc[record1, 'Name']}) and {record2} ({df.loc[record2, 'Name']})")
#             continue

#         merged_row = df.loc[record1].copy()
#         for column in df.columns:
#             value1 = df.loc[record1, column]
#             value2 = df.loc[record2, column]

#             if pd.isna(value1) and not pd.isna(value2):
#                 merged_row[column] = value2
#             elif not pd.isna(value1) and pd.isna(value2):
#                 merged_row[column] = value1
#             elif value1 != value2:
#                 if column == "Name":
#                     # Daha uzun olan ismi tercih et
#                     merged_row[column] = value1 if len(value1) > len(value2) else value2
#                 elif column == "Date":
#                     # Tarihler arasında toleranslı karşılaştırma
#                     date1 = pd.to_datetime(value1, format="%d/%m/%Y", errors="coerce")
#                     date2 = pd.to_datetime(value2, format="%d/%m/%Y", errors="coerce")
#                     if pd.notna(date1) and pd.notna(date2):
#                         merged_row[column] = min(date1, date2).strftime("%d/%m/%Y")
#                     else:
#                         merged_row[column] = value1 if pd.notna(date1) else value2
#                 elif column == "Age":
#                     # Tam yaş bilgisi öncelikli olmalı
#                     if isinstance(value2, (int, float)) and not isinstance(value1, (int, float)):
#                         merged_row[column] = value2
#                     elif isinstance(value1, (int, float)) and not isinstance(value2, (int, float)):
#                         merged_row[column] = value1
#                     elif isinstance(value1, (int, float)) and isinstance(value2, (int, float)):
#                         merged_row[column] = min(value1, value2)
#                     else:
#                         merged_row[column] = value1
#                 elif column == "City":
#                     # Şehir birleştirme ve normalizasyon
#                     if value1 in ["Unknown", "null", "", "None", "'None'"]:
#                         merged_row[column] = value2
#                     elif value2 in ["Unknown", "null", "", "None", "'None'"]:
#                         merged_row[column] = value1
#                     elif value1 != value2:
#                         logs.append(f"City conflict: {value1} vs {value2}. Keeping {value1}")
#                         merged_row[column] = value1
#                 else:
#                     logs.append(f"Conflict in {column}: {value1} vs {value2}. Keeping {value1}")
#                     merged_row[column] = value1

#         merged_rows.append(merged_row)
#         merged_indices.update([record1, record2])

#         logs.append(f"Merged: {record1} ({df.loc[record1, 'Name']}) with {record2} ({df.loc[record2, 'Name']})")

#     merged_df = df.drop(index=list(merged_indices))
#     merged_df = pd.concat([merged_df, pd.DataFrame(merged_rows)], ignore_index=True)

#     # Tarih sırasına göre sıralama
#     merged_df["SortableDate"] = pd.to_datetime(merged_df["Date"], format="%d/%m/%Y", errors="coerce")
#     merged_df = merged_df.sort_values(by="SortableDate").drop(columns=["SortableDate"]).reset_index(drop=True)

#     # Log dosyasını kaydet
#     with open(log_path, "w", encoding="utf-8") as log_file:
#         log_file.write("\n".join(logs))
#     with open("df_merge_debug_log.txt", "w", encoding="utf-8") as debug_file:
#         debug_file.write("\n".join(debug_logs))

#     return merged_df

def merge_records(df, matches, log_path=r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\df_merge_log.txt"):
    """
    Eşleşen kayıtları birleştirir, hataları loglar ve tarih sırasına göre düzenler.
    """
    logs = []
    debug_logs = []
    merged_indices = set()
    merged_rows = []

    for record1, record2 in matches:
        if record1 in merged_indices or record2 in merged_indices:
            debug_logs.append(f"Skipped: One of the records ({record1}, {record2}) already merged.")
            continue

        if record1 not in df.index or record2 not in df.index:
            debug_logs.append(f"Skipped: One of the records ({record1}, {record2}) does not exist.")
            continue

        row1, row2 = df.loc[record1], df.loc[record2]
        
        # Tarih ve şehir kontrolü
        city1 = normalize_city_name(row1["City"]) if row1["City"] else None
        city2 = normalize_city_name(row2["City"]) if row2["City"] else None
        if city1 != city2:
            debug_logs.append(f"City mismatch: {city1} vs {city2}. Skipping merge.")
            continue
        
        if not should_merge_records(row1, row2):
            debug_logs.append(f"Records not merged: {record1} ({row1['Name']}) and {record2} ({row2['Name']})")
            continue

        # Veriyi birleştir
        merged_row = row1.copy()
        for column in df.columns:
            value1 = row1[column]
            value2 = row2[column]

            if pd.isna(value1) and not pd.isna(value2):
                merged_row[column] = value2
            elif not pd.isna(value1) and pd.isna(value2):
                merged_row[column] = value1
            elif value1 != value2:
                if column == "Name":
                    # Daha uzun olan ismi tercih et
                    merged_row[column] = value1 if len(value1) > len(value2) else value2
                elif column == "Date":
                    # Tarihler arasında toleranslı karşılaştırma
                    date1 = pd.to_datetime(value1, format="%d/%m/%Y", errors="coerce")
                    date2 = pd.to_datetime(value2, format="%d/%m/%Y", errors="coerce")
                    if pd.notna(date1) and pd.notna(date2):
                        merged_row[column] = min(date1, date2).strftime("%d/%m/%Y")
                    else:
                        merged_row[column] = value1 if pd.notna(date1) else value2
                elif column == "City":
                    # Şehir birleştirme: "Unknown" değerlerini göz ardı et
                    if value1 in ["Unknown", "null", "", "None", "'None'"]:
                        merged_row[column] = value2
                    elif value2 in ["Unknown", "null", "", "None", "'None'"]:
                        merged_row[column] = value1
                    else:
                        logs.append(f"City conflict: {value1} vs {value2}. Keeping {value1}")
                        merged_row[column] = value1
                else:
                    logs.append(f"Conflict in {column}: {value1} vs {value2}. Keeping {value1}")
                    merged_row[column] = value1

        merged_rows.append(merged_row)
        merged_indices.update([record1, record2])

        logs.append(f"Merged: {record1} ({row1['Name']}) with {record2} ({row2['Name']})")

    merged_df = df.drop(index=list(merged_indices))
    merged_df = pd.concat([merged_df, pd.DataFrame(merged_rows)], ignore_index=True)

    # Tarih sırasına göre sıralama
    merged_df["SortableDate"] = pd.to_datetime(merged_df["Date"], format="%d/%m/%Y", errors="coerce")
    merged_df = merged_df.sort_values(by="SortableDate").drop(columns=["SortableDate"]).reset_index(drop=True)

    # Log dosyasını kaydet
    with open(log_path, "w", encoding="utf-8") as log_file:
        log_file.write("\n".join(logs))
    with open("df_merge_debug_log.txt", "w", encoding="utf-8") as debug_file:
        debug_file.write("\n".join(debug_logs))

    return merged_df

manual_overrides = {
    # Standard mappings (existing)
    'adana': 'Adana', 'Adana': 'Adana',
    'adıyaman': 'Adıyaman', 'Adıyaman': 'Adıyaman', 'Adiyaman': 'Adıyaman',
    'afyon': 'Afyonkarahisar', 'Afyon': 'Afyonkarahisar',
    'afyonkarahisar': 'Afyonkarahisar', 'Afyonkarahisar': 'Afyonkarahisar',
    'ağrı': 'Ağrı', 'Ağrı': 'Ağrı', 'Agri': 'Ağrı',
    'agrı': 'Ağrı', 'Agrı': 'Ağrı', 'Doğu Beyazıt' : 'Ağrı',
    'Aksaray':'Aksaray',
    'amasya': 'Amasya', 'Amasya': 'Amasya',
    'ankara': 'Ankara', 'Ankara': 'Ankara',
    'ankarae': 'Ankara', 'Ankarae': 'Ankara', 'Polatlı' : 'Ankara', 'Sincan' : 'Ankara',
    'antalya': 'Antalya', 'Antalya': 'Antalya', 'Kaş':'Antalya', 'Alanya':'Antalya', 'Aksu': 'Antalya',
    'Ardahan' : 'Ardahan',
    'artvin': 'Artvin', 'Artvin': 'Artvin',
    'aydın': 'Aydın', 'Aydın': 'Aydın', 'Aydin': 'Aydın', 'Kuşadası': 'Aydın',
    'Didim': 'Aydın', 'Ayden': 'Aydın', 'Çine' : 'Aydın', 
    'balıkesir': 'Balıkesir', 'Balıkesir': 'Balıkesir', 'Balikesir': 'Balıkesir', 
    'Ayvalık': 'Balıkesir', 'Edremit' : 'Balıkesir',
    'Bartın': 'Bartın', 'Bartin': 'Bartın',
    'Batman': 'Batman',
    'Bayburt': 'Bayburt',
    'bilecik': 'Bilecik', 'Bilecik': 'Bilecik',
    'bingöl': 'Bingöl', 'Bingöl': 'Bingöl', 'Bingol': 'Bingöl',
    'bingöl': 'Bingöl',
    'bitlis': 'Bitlis', 'Bitlis': 'Bitlis',
    'bolu': 'Bolu', 'Bolu': 'Bolu',
    'burdur': 'Burdur', 'Burdur': 'Burdur',
    'bursa': 'Bursa', 'Bursa': 'Bursa', 'Gemlik' : 'Bursa',
    'çanakkale': 'Çanakkale', 'Çanakkale': 'Çanakkale', 'Canakkale': 'Çanakkale', 'Lapseki' : 'Çanakkale',
    'çankırı': 'Çankırı', 'Çankırı': 'Çankırı', 'Çankiri': 'Çankırı', 'Cankırı': 'Çankırı',
    'çorum': 'Çorum', 'Çorum': 'Çorum', 'Corum': 'Çorum', 'Osmancık': 'Çorum',
    'denizli': 'Denizli', 'Denizli': 'Denizli',
    'diyarbakır': 'Diyarbakır', 'Diyarbakır': 'Diyarbakır', 'Diyarbakir': 'Diyarbakır', 
    'Diyarbaır' : 'Diyarbakır', 'Ergani' : 'Diyarbakır',
    'düzce': 'Düzce', 'Düzce': 'Düzce', 'Duzce': 'Düzce',
    'edirne': 'Edirne', 'Edirne': 'Edirne', 'Keşan' : 'Edirne',
    'elazığ': 'Elazığ', 'Elazığ': 'Elazığ', 'Elazig': 'Elazığ', 'Ekazığ' : 'Elazığ', 'Elazıg' : 'Elazığ',
    'erzincan': 'Erzincan', 'Erzincan': 'Erzincan',
    'erzurum': 'Erzurum', 'Erzurum': 'Erzurum',
    'eskişehir': 'Eskişehir', 'Eskişehir': 'Eskişehir', 'Eskisehir': 'Eskişehir',
    'gaziantep': 'Gaziantep', 'Gaziantep': 'Gaziantep', 'Gazianteop': 'Gaziantep',
    'giresun': 'Giresun', 'Giresun': 'Giresun',
    'gümüşhane': 'Gümüşhane', 'Gümüşhane': 'Gümüşhane', 'Gumushane': 'Gümüşhane', 'Gümüshane' : 'Gümüşhane',
    'hakkari': 'Hakkari', 'Hakkari': 'Hakkari',
    'hatay': 'Hatay', 'Hatay': 'Hatay',
    'ığdır': 'Iğdır', 'Iğdır': 'Iğdır', 'Igdir': 'Iğdır', 'İğdır':'Iğdır', 'Iğdır' : 'Iğdır',
    'ısparta': 'Isparta', 'Isparta': 'Isparta', 'İsparta' : 'Isparta', 'Eğirdir' : 'Isparta',
    'istanbul': 'İstanbul', 'Istanbul': 'İstanbul', 'Sultangazi': 'İstanbul', 'Tuzla': 'İstanbul',
    'İsstanbul' : 'İstanbul', 'Küçükçekmece': 'İstanbul', 'Arnavutköy' : 'İstanbul', 'Silivri' : 'İstanbul',
    'İzmir':'İzmir','izmir': 'İzmir', 'Izmir': 'İzmir', 'Çiğli' : 'İzmir', 'Torbalı' : 'İzmir', 'Buca' : 'İzmir', 
    'Ödemiş' : 'İzmir', 'İzmi̇R' : 'İzmir',
    'kahramanmaraş': 'Kahramanmaraş', 'Kahramanmaraş': 'Kahramanmaraş', 
    'K. Maras': 'Kahramanmaraş', 'Kahrmanmaraş' : 'Kahramanmaraş',
    'karabük': 'Karabük', 'Karabük': 'Karabük', 'Karabuk': 'Karabük', 'Safranbolu' : 'Karabük',
    'karaman': 'Karaman', 'Karaman': 'Karaman',
    'kars': 'Kars', 'Kars': 'Kars',
    'kastamonu': 'Kastamonu', 'Kastamonu': 'Kastamonu', 'Kastomonu': 'Kastamonu',
    'kayseri': 'Kayseri', 'Kayseri': 'Kayseri',
    'kırıkkale': 'Kırıkkale', 'Kırıkkale': 'Kırıkkale', 'Kırııkkale': 'Kırıkkale', 'Kinkkale' : 'Kırıkkale',
    'kırklareli': 'Kırklareli', 'Kırklareli': 'Kırklareli', 'Kirklareli': 'Kırklareli', 'Kırlareli' : 'Kırklareli',
    'Kırşehir' : 'Kırşehir', 'Kirsehir' : 'Kırşehir',
    'kilis': 'Kilis', 'Kilis': 'Kilis',
    'kocaeli': 'Kocaeli', 'Kocaeli': 'Kocaeli', 'Karamürsel': 'Kocaeli', 'İzmit': 'Kocaeli', 'Gebze':'Kocaeli',
    'Konya':'Konya',
    'kütahya': 'Kütahya', 'Kütahya': 'Kütahya', 'Kutahya': 'Kütahya',
    'malatya': 'Malatya', 'Malatya': 'Malatya',
    'manisa': 'Manisa', 'Manisa': 'Manisa', 'Saruhan':'Manisa', 'Akhisar' : 'Manisa',
    'mardin': 'Mardin', 'Mardin': 'Mardin', 'Nusaybin' : 'Mardin', 'Mazıdağı':'Mardin', 'Mardın' : 'Mardin',
    'mersin': 'Mersin', 'Mersin': 'Mersin',
    'muğla': 'Muğla', 'Muğla': 'Muğla', 'Mugla': 'Muğla', 'Fetyhiye' : 'Muğla', 'Orhaniye' :'Muğla',
    'Marmaris' : 'Muğla', 'Bodrum' : 'Muğla', 'Fethiye' : 'Muğla', 'Fetihiye' : 'Muğla', 'Datça' : 'Muğla',
    'muş': 'Muş', 'Muş': 'Muş', 'Mus' : 'Muş',
    'nevşehir': 'Nevşehir', 'Nevşehir': 'Nevşehir', 'Nevsehir': 'Nevşehir',
    'niğde': 'Niğde', 'Niğde': 'Niğde', 'Nigde':'Niğde',
    'ordu': 'Ordu', 'Ordu': 'Ordu', 'Fatsa' : 'Ordu',
    'osmaniye': 'Osmaniye', 'Osmaniye': 'Osmaniye',
    'rize': 'Rize', 'Rize': 'Rize',
    'sakarya': 'Sakarya', 'Sakarya': 'Sakarya', 'Adapazarı': 'Sakarya', 'Akyazı':'Sakarya',
    'samsun': 'Samsun', 'Samsun': 'Samsun',
    'şanlıurfa': 'Şanlıurfa', 'Şanlıurfa': 'Şanlıurfa', 'Sanliurfa': 'Şanlıurfa', 
    'urfa' : 'Şanlıurfa', 'Urfa':'Şanlıurfa', 'Siverek':'Şanlıurfa',
    'siirt': 'Siirt', 'Siirt': 'Siirt',
    'sinop': 'Sinop', 'Sinop': 'Sinop',
    'sivas': 'Sivas', 'Sivas': 'Sivas',
    'şırnak': 'Şırnak', 'Şırnak': 'Şırnak', 'Sirnak': 'Şırnak',
    'tekirdağ': 'Tekirdağ', 'Tekirdağ': 'Tekirdağ', 'Tekirdag': 'Tekirdağ', 'Çorlu' : 'Tekirdağ',
    'tokat': 'Tokat', 'Tokat': 'Tokat',
    'trabzon': 'Trabzon', 'Trabzon': 'Trabzon',
    'tunceli': 'Tunceli', 'Tunceli': 'Tunceli', 'Dersim':'Tunceli',
    'uşak': 'Uşak', 'Uşak': 'Uşak', 'Usak': 'Uşak',
    'van': 'Van', 'Van': 'Van',
    'yalova': 'Yalova', 'Yalova': 'Yalova', 'Gazipaşa': 'Yalova',
    'yozgat': 'Yozgat', 'Yozgat': 'Yozgat',
    'zonguldak': 'Zonguldak', 'Zonguldak': 'Zonguldak', 'Zinguldak': 'Zonguldak', 'Ereğli': 'Zonguldak',
    'Devrek' : 'Zonguldak'
}

# # Normalize manual overrides
# manual_overrides = {
#     normalize_city_name(k): normalize_city_name(v) for k, v in manual_overrides.items()
# }

# UTF-8 standardını ayarladık.
try:
    sys.stdout.reconfigure(encoding='utf-8')  
except AttributeError:
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

# anitsayaci.csv dosyasını yükle
try:
    csv_path_1 = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\anitsayaci.csv"
    anitsayaci_data = pd.read_csv(csv_path_1, encoding='utf-8')
    anitsayaci_data = apply_normalization(anitsayaci_data, column_name='City')
    print("Successfully loaded femicide data from anitsayaci.csv")

    # Verileri temizleme
    for col in anitsayaci_data.columns:
        anitsayaci_data[col] = (
            anitsayaci_data[col]
            .astype(str)
            .str.replace('{', '', regex=False)  # Süslü parantezleri kaldır
            .str.replace('}', '', regex=False)  # Süslü parantezleri kaldır
            .str.replace('{None}', '', regex=False)  # 'None' ifadelerini kaldır
            .str.replace("'", '', regex=False)  # Tek tırnak işaretlerini kaldır
            .str.strip()  # Fazladan boşlukları kaldır
    )
    
    # Yaş sütununu dönüştür
    anitsayaci_data_deneme = process_age_column_anitsayaci(anitsayaci_data)
    # # Benzersiz değerleri kontrol edin
    # print("Final Age values in anitsayaci_data_deneme:", anitsayaci_data_deneme['Age'].unique())
except Exception as e:
    print(f"Error loading femicide data from anitsayaci.csv: {e}")
    sys.exit(1)

# kadincinayetleriorg.csv dosyasını yükle
try:
    csv_path_2 = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\kadincinayetleriorg.csv"
    kadin_c_d_data_deneme = pd.read_csv(csv_path_2, encoding='utf-8')
    kadin_c_d_data_deneme = apply_normalization(kadin_c_d_data_deneme, column_name='İl')
    print("Successfully loaded femicide data from kadincinayetleriorg.csv")
    
except Exception as e:
    print(f"Error loading femicide data from kadincinayetleriorg.csv: {e}")
    sys.exit(1)

# kadincinayetleriorg.csv sütun isimlerini düzenle
kadin_c_d_data_deneme = kadin_c_d_data_deneme.rename(columns={
    kadin_c_d_data_deneme.columns[1]: 'Name', 
    kadin_c_d_data_deneme.columns[2]: 'Age',
    kadin_c_d_data_deneme.columns[3]: 'Date',
    kadin_c_d_data_deneme.columns[4]: 'District',
    kadin_c_d_data_deneme.columns[5]: 'City',
    kadin_c_d_data_deneme.columns[6]: 'Relation with murderer',
    kadin_c_d_data_deneme.columns[7]: 'Reason'
})

# Yaş sütununu sayısal türe dönüştür
kadin_c_d_data_deneme['Age'] = pd.to_numeric(kadin_c_d_data_deneme['Age'], errors='coerce')

# Ortak sütunları birleştirme
common_columns = list(set(anitsayaci_data_deneme.columns).intersection(set(kadin_c_d_data_deneme.columns)))
df_deneme = pd.concat([anitsayaci_data_deneme[common_columns], kadin_c_d_data_deneme[common_columns]], ignore_index=True)
# Tekrarlayan kayıtları birleştirerek temizleme.
df_deneme = merge_duplicates(df_deneme)

# Tarihi doğru sırada sıralama
df_deneme['SortableDate'] = df_deneme['Date'].str[-4:] + '/' + df_deneme['Date'].str[3:5] + '/' + df_deneme['Date'].str[:2]
df_deneme = df_deneme.sort_values(by='SortableDate').drop(columns=['SortableDate'])

# İstenilen sütun sırası
desired_column_order = ['Name', 'Age', 'City', 'Date', 'Reason', 'Relation with murderer']
df_deneme = df_deneme[desired_column_order]
df_deneme.to_csv('unfiltered_merged_femicide_df.csv', index=False)

# Record linkage işlemleri
file_path = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\unfiltered_merged_femicide_df.csv"
df = pd.read_csv(file_path)

# # Yaş sütununu sayısal türe dönüştür
# df['Age'] = pd.to_numeric(df['Age'], errors='coerce')

# Yaş verilerini ayrıştır
df['NumericAge'] = pd.to_numeric(df['Age'], errors='coerce')  # Sayısal değerleri koru
df['AgeCategory'] = df['Age'].where(df['NumericAge'].isna(), None)  # Sayısal olmayanları taşı

# İndeksleme ve eşleştirme
indexer = recordlinkage.Index()
indexer.block('City')  # Şehir bilgisine göre bloklama
pairs = indexer.index(df)

# Eşleşme ölçütlerini tanımlama
compare = recordlinkage.Compare()
compare.string('Name', 'Name', method='jarowinkler', threshold=0.85, label='Name')
compare.string('City', 'City', method='levenshtein', threshold=0.8, label='City')
compare.string('Date', 'Date', method='levenshtein', threshold=0.8, label='Date')
compare.numeric('NumericAge', 'NumericAge', method='gauss', offset=2.0, label='Age')  # Yaş toleransı

# Benzerlik hesaplama ve eşleşme seçimi
features = compare.compute(pairs, df)
matches = features[features.sum(axis=1) >= 3].index

# Birleştirilmiş veriyi kaydet
merged_df = merge_records(df, matches)

# İstenmeyen sütunları kaldır
columns_to_remove = ['NumericAge', 'AgeCategory']
merged_df = merged_df.drop(columns=columns_to_remove, errors='ignore')  # Sütun yoksa hata verme

# Sütun türlerini kontrol ederek uygun değerlerle doldur
for column in merged_df.columns:
    if merged_df[column].dtype == 'float64':
        merged_df[column] = merged_df[column].fillna(float('NaN'))  # NaN yaz
    else:
        merged_df[column] = merged_df[column].fillna("null")  # Diğer türlerde null yaz

# Anlamsız verileri bulma
anlamsiz_veriler = ['Bilinmiyor', 'bilinmiyor', 'Tespit Edilemeyen', 'tespit edilemeyen', 'Tespit Edilemeyen-','Tespit Edilemyen','Tespit Edilmeyen','Tespit Edileyemeyn','Tespit Edllemeyen','Tespit Edliemeyen','Tespite Edilemeyen','Tespit Edllmeyen','Tespit Edileyen','Tespit Edilemeyn','Tespit Edilemeyene','Tespit Edielemeyen','Tespit  Edilemeyen','Tespit Edilemeyene','Tespit EdilemeyenBilinmiyor','Tespit Edilemeyenr','Tespit Edlemeyen','Tespi Edilemeyen']
# Reason sütununda anlamlı olmayan verileri temizleme
merged_df['Reason'] = merged_df['Reason'].apply(lambda x: "null" if x in anlamsiz_veriler else x)
# Relation with murderer sütununda anlamlı olmayan verileri temizleme
merged_df['Relation with murderer'] = merged_df['Relation with murderer'].apply(lambda x: "null" if x in anlamsiz_veriler else x)

# Age sütununu tam sayıya dönüştür
merged_df['Age'] = merged_df['Age'].apply(
    lambda x: int(float(x)) if pd.notnull(x) and str(x).replace('.', '', 1).isdigit() else x)
# Düzenlenmiş dosyayı kaydet
output_path = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\merged_femicide_df.csv"
merged_df.to_csv(output_path, index=False, encoding='utf-8-sig')

print(f"Eşleşen ve birleştirilen veri, '{output_path}' dosyasına kaydedildi.")
