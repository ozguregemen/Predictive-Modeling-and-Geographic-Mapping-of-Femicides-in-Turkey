import pandas as pd
import sys
import codecs
import unicodedata
from datetime import timedelta
import time
from difflib import SequenceMatcher

# UTF-8 standardını ayarladık
try:
    sys.stdout.reconfigure(encoding='utf-8')  
except AttributeError:
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

# Manual overrides for city normalization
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
    'kocaeli': 'Kocaeli', 'Kocaeli': 'Kocaeli', 'Karamürsel': 'Kocaeli', 'İzmit': 'Kocaeli', 'Gebze':'Kocaeli', 'İzmit': 'Kocaeli', 'izmit': 'Kocaeli', 'Izmit': 'Kocaeli',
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

# log file path
matched_log_file = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\matched_log.txt"
unmatched_log_file = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\unmatched_log.txt"

# Log dosyalarını temizle
with open("matched_log.txt", "w", encoding="utf-8") as file:
    file.write("[INFO] Matched records log initialized.\n")
    file.write("\n")

with open("unmatched_log.txt", "w", encoding="utf-8") as file:
    file.write("[INFO] Unmatched records log initialized.\n")
    file.write("\n")

# Fonksiyonlar
def clean_columns(data):
    for col in data.columns:
        data[col] = (
            data[col]
            .astype(str)
            .str.replace('{', '', regex=False)
            .str.replace('}', '', regex=False)
            .str.replace('{None}', '', regex=False)
            .str.replace("'", '', regex=False)
            .str.strip()
        )
    return data

def save_to_csv(data, path, message):
    data.to_csv(path, index=False, encoding='utf-8')
    print(message)

def sort_by_date(data, date_column):
    if date_column not in data.columns:
        print(f"Error: '{date_column}' column is missing in the data.")
        sys.exit(1)
    
    data[date_column] = pd.to_datetime(data[date_column], format='%d/%m/%Y', errors='coerce')
    data.sort_values(by=date_column, ascending=True, inplace=True)
    data[date_column] = data[date_column].dt.strftime('%d/%m/%Y')
    return data

def normalize_city_name(city):
    """Normalize city names."""
    if not isinstance(city, str) or city.lower() in ["none", "null", "nan", ""]:
        return "Unknown"
    
    # Şehir adını normalize et
    city = city.strip("{}' ").strip()
    city = unicodedata.normalize('NFKC', city).title()
    
    # Eşleştirme için manual_overrides kontrolü
    normalized_city = manual_overrides.get(city, manual_overrides.get(city.lower(), city))
    return normalized_city

def apply_normalization(df, column_name='City'):
    """Apply normalization and manual overrides to a DataFrame."""
    df[column_name] = df[column_name].apply(normalize_city_name)
    return df

def extract_name_parts(name):
    """
    Name sütunundan isim ve soyisim bilgilerini ayırır.
    """
    if not isinstance(name, str) or name.strip() == "":
        return "", ""  # Geçersiz isim varsa boş döner
    
    parts = name.split()
    if len(parts) > 1:
        first_name = " ".join(parts[:-1])  # Son kelime hariç tümü isim
        last_name = parts[-1]  # Son kelime soyisim
    else:
        first_name = parts[0]  # Tek kelime varsa isim olarak kabul edilir
        last_name = ""  # Soyisim yok
    return first_name.strip(), last_name.strip()

def split_name_column(df):
    """
    Name sütununu Name ve Surname sütunlarına ayırır.
    Kısaltmalar durumunda Name ve Surname'i doğru şekilde işler.
    """
    def process_name(name):
        if not isinstance(name, str) or name.strip() == "":
            return "", ""  # Geçersiz isim varsa boş döner
        
        parts = name.split()
        if len(parts) == 1 and '.' in parts[0]:  # Eğer tek bir kısaltma varsa
            initials = parts[0].split('.')
            initials = [i + "." for i in initials if i]  # Her harfin yanına nokta ekle
            if len(initials) == 2:
                return initials[0], initials[1]
            return initials[0], ""
        elif len(parts) > 1:
            first_name = " ".join(parts[:-1])  # Son kelime hariç tümü isim
            last_name = parts[-1]  # Son kelime soyisim
        else:
            first_name = parts[0]
            last_name = ""
        return first_name.strip(), last_name.strip()
    
    df[['Name', 'Surname']] = df['Name'].apply(
        lambda x: pd.Series(process_name(x))
    )
    return df

def resolve_last_name(row1, row2):
    """Soyadı seçerken en uzun olanı veya dolu olanı tercih eder."""
    last_name1 = row1.get("Surname", "")
    last_name2 = row2.get("Surname", "")

    if pd.isna(last_name1) or last_name1 in ["Unknown", "", None]:
        return last_name2
    if pd.isna(last_name2) or last_name2 in ["Unknown", "", None]:
        return last_name1

    # Her ikisi de doluysa daha uzun olanı al
    return last_name1 if len(last_name1) >= len(last_name2) else last_name2

def reorder_columns(df):
    """
    DataFrame sütunlarını yeniden sıralar.
    """
    columns = ['Name', 'Surname', 'Age', 'City', 'Date', 'Reason', 'Relation with murderer', 'Method of killing', 'Murderer status']
    return df[columns]

def date_within_tolerance_vectorized(df1, df2, date_column, tolerance_days=2):
    """Vektörel tarih toleransı kontrolü."""
    df1[date_column] = pd.to_datetime(df1[date_column], format="%d/%m/%Y", errors="coerce")
    df2[date_column] = pd.to_datetime(df2[date_column], format="%d/%m/%Y", errors="coerce")
    
    df1_start = df1[date_column] - timedelta(days=tolerance_days)
    df1_end = df1[date_column] + timedelta(days=tolerance_days)

    return df1_start, df1_end

def is_similar(a, b, threshold=0.8):
    """Check if two strings are similar using SequenceMatcher."""
    if not a or not b:  # Boş değerler için False döndür
        return False
    return SequenceMatcher(None, a.lower(), b.lower()).ratio() > threshold

def normalize_text(text):
    """Türkçe karakterleri normalize eder."""
    if not isinstance(text, str):
        return text
    text = text.strip().lower()
    translation_table = str.maketrans("çğıöşü", "cgiosu")
    return text.translate(translation_table)

def names_match_vectorized(df1, df2, name_column="Name", surname_column="Surname"):
    """
    İsim ve soyisim eşleşmesini vektörel olarak kontrol eder.
    """
    df1_names = df1[name_column].str.lower().str.strip().fillna("")
    df2_names = df2[name_column].str.lower().str.strip().fillna("")
    
    df1_surnames = df1[surname_column].str.lower().str.strip().fillna("")
    df2_surnames = df2[surname_column].str.lower().str.strip().fillna("")
    
    # İsim baş harfi ve tam eşleşme kontrolü
    name_matches = (df1_names.values[:, None] == df2_names.values) | \
                   (df1_names.str[0].values[:, None] == df2_names.str[0].values)
    
    # Soyisim için tam eşleşme ve kısaltma kontrolü
    surname_matches = (df1_surnames.values[:, None] == df2_surnames.values) | \
                      (df1_surnames.str[0].values[:, None] == df2_surnames.str[0].values) | \
                      (df1_surnames.str.len().values[:, None] == 2) & \
                      (df1_surnames.str[1].values[:, None] == ".") & \
                      (df1_surnames.str[0].values[:, None] == df2_surnames.str[0].values)

    return name_matches & surname_matches

def resolve_age(age1, age2):
    """
    Yaş değerlerini karşılaştırır ve en doğru olanı seçer.
    - Öncelik sırasına göre: Geçerli olan sayısal değer, ardından dolu string değer.
    """
    # Eğer age1 geçerli değilse veya "Reşit" ya da "Reşit Değil" ise, age2'yi döndür
    if pd.isna(age1) or age1 in ["Unknown", "", None, "Reşit", "Reşit Değil"]:
        return age2
    # Eğer age2 geçerli değilse, age1'i döndür
    if pd.isna(age2) or age2 in ["Unknown", "", None, "Reşit", "Reşit Değil"]:
        return age1
    # Her ikisi de doluysa, sayısal olanı tercih et
    try:
        age1 = int(age1)
        age2 = int(age2)
        return max(age1, age2)  # İkisi de sayısalsa daha büyük olanı al
    except ValueError:
        return age1  # Sayıya çevrilemeyen varsa age1'i döndür

def resolve_city(city1, city2):
    """
    Şehirleri birleştirirken daha doğru olanı seçer.
    """
    # Eğer city1 geçersizse, city2'yi döndür
    if pd.isna(city1) or city1 in ["Unknown", "", None]:
        return city2
    # Eğer city2 geçersizse, city1'i döndür
    if pd.isna(city2) or city2 in ["Unknown", "", None]:
        return city1
    # Her iki şehir de geçerliyse, daha anlamlı olanı döndür
    return city1 if city1 != "Unknown" else city2

def write_log(log_file, message, stage="INFO"):
    """Log dosyasına bilgi yazar."""
    with open(log_file, "a", encoding="utf-8") as file:
        file.write(f"[{stage}] {message}\n")

def log_matched_records(log_file, source_row, target_row, result_row):
    """Eşleşen kayıtları logla."""
    with open(log_file, "a", encoding="utf-8") as file:
        file.write("[MATCHED] Source: ")
        file.write(str(source_row))
        file.write("\n")
        file.write(" | Target: ")
        file.write(str(target_row))
        file.write("\n")
        file.write(" -> Result: ")
        file.write(str(result_row))
        file.write("\n")
        file.write("\n")

def log_unmatched_records(log_file, unmatched_row):
    """Eşleşmeyen kayıtları logla."""
    with open(log_file, "a", encoding="utf-8") as file:
        file.write(f"Details: {unmatched_row}\n")
        file.write("\n")

def merge_records_vectorized(df1, df2, date_column="Date"):
    """Optimize edilmiş birleştirme işlemi."""

    df1_start, df1_end = date_within_tolerance_vectorized(df1, df2, date_column)
    
    name_matches = names_match_vectorized(df1, df2)  # İsim eşleşmeleri

    merged_records = []
    matched_indices = set()
    matched_count = 0
    for idx1, (start, end) in enumerate(zip(df1_start, df1_end)):
        date_matches = (df2[date_column] >= start) & (df2[date_column] <= end)
        matches = df2[date_matches & name_matches[idx1]]

        if not matches.empty:
            matched_count += len(matches)  # Eşleşen kayıt sayısını artır
            for idx2, row2 in matches.iterrows():
                if idx2 not in matched_indices:
                    merged_row = df1.iloc[idx1].combine_first(row2)
                    
                    # Yaş karşılaştırma ve doğru değeri seçme
                    merged_row["Age"] = resolve_age(merged_row["Age"], row2["Age"])

                    # City sütununu güncelle
                    merged_row["City"] = resolve_city(df1.iloc[idx1]["City"], row2["City"])
                    
                     # Eşleşen kayıtları logla
                    log_matched_records(matched_log_file, df1.iloc[idx1].to_dict(), row2.to_dict(), merged_row.to_dict())

                    merged_records.append(merged_row)
                    matched_indices.add(idx2)
                    break
        else:
            merged_records.append(df1.iloc[idx1])
            log_unmatched_records(unmatched_log_file, df1.iloc[idx1].to_dict())

    for idx2, row2 in df2.iterrows():
        if idx2 not in matched_indices:

            log_unmatched_records(unmatched_log_file, row2.to_dict())

            # Eksik yaşı tamamla ve kaydı ekle
            row2["Age"] = resolve_age("Unknown", row2["Age"])  # Eksik değeri tamamla
            merged_records.append(row2)

    return pd.DataFrame(merged_records)

def fill_missing_values(df):
    """
    DataFrame'deki tüm eksik veya boş değerleri 'Unknown' ile doldurur.
    """
    return df.fillna("Unknown").replace(["", "None"], "Unknown")

# Dosya yolları
csv_input_file_anitsayaci = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\anitsayaci.csv"
csv_input_file_kadincinayetleriorg = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\kadincinayetleriorg.csv"
csv_output_file_anitsayaci = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\updated_anitsayaci.csv"
csv_output_file_kadincinayetleriorg = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\updated_kadincinayetleriorg.csv"

# anitsayaci.csv dosyasını yükle
try:
    anitsayaci_data = pd.read_csv(csv_input_file_anitsayaci, encoding='utf-8')
    print("Successfully loaded femicide data from anitsayaci.csv")

    # Satırlardaki süslü parantez, kesme işareti vb. bilgileri kaldırma.
    anitsayaci_data = clean_columns(anitsayaci_data)

    # Name ve Surname sütunlarını ayırma.
    anitsayaci_data = split_name_column(anitsayaci_data)

    # Şehir isimlerini normalize etme.
    anitsayaci_data = apply_normalization(anitsayaci_data, 'City')

    # İstenmeyen sütunları kaldırma.
    anitsayaci_data.drop(anitsayaci_data.columns[[6]], axis=1, inplace=True)

    # Tarihe göre sıralama
    anitsayaci_data = sort_by_date(anitsayaci_data, 'Date')

    # Sütunları sıralama.
    anitsayaci_data = reorder_columns(anitsayaci_data)

    # Dosyayı kaydetme.
    save_to_csv(anitsayaci_data, csv_output_file_anitsayaci, "Updated data has been saved to updated_anitsayaci.csv")
except Exception as e:
    print(f"Error loading femicide data from anitsayaci.csv: {e}")
    sys.exit(1)

# kadincinayetleriorg.csv dosyasını yükle
try:
    kadincinayetleri_data = pd.read_csv(csv_input_file_kadincinayetleriorg, encoding='utf-8')
    print("Successfully loaded femicide data from kadincinayetleriorg.csv")
    kadincinayetleri_data = clean_columns(kadincinayetleri_data)
    
    # Sütun isimlerini doğru bir şekilde ayarlıyoruz
    kadincinayetleri_data = kadincinayetleri_data.rename(columns={
        kadincinayetleri_data.columns[1]: 'Name',
        kadincinayetleri_data.columns[2]: 'Age',
        kadincinayetleri_data.columns[3]: 'Date',
        kadincinayetleri_data.columns[4]: 'District',
        kadincinayetleri_data.columns[5]: 'City',
        kadincinayetleri_data.columns[6]: 'Relation with murderer',
        kadincinayetleri_data.columns[7]: 'Reason'
    })
    
    # Gereksiz sütunları kaldırma
    kadincinayetleri_data.drop(kadincinayetleri_data.columns[[0, 4]], axis=1, inplace=True)

    # Yeni sütunlar ekleme
    kadincinayetleri_data['Method of killing'] = 'Unknown' 
    kadincinayetleri_data['Murderer status'] = 'Unknown'

    # Tarihe göre sıralama
    kadincinayetleri_data = sort_by_date(kadincinayetleri_data, 'Date')

    # Name ve Surname sütunlarını ayırma
    kadincinayetleri_data = split_name_column(kadincinayetleri_data)
    
    # Şehir isimlerini normalize etme
    kadincinayetleri_data = apply_normalization(kadincinayetleri_data, 'City')
    
    # Sütunları sıralama
    kadincinayetleri_data = reorder_columns(kadincinayetleri_data)
    
    # Age sütununu integer değerlere dönüştürme
    kadincinayetleri_data["Age"] = pd.to_numeric(kadincinayetleri_data["Age"], errors="coerce")  # Geçersizleri NaN yapar
    kadincinayetleri_data["Age"] = kadincinayetleri_data["Age"].fillna(-1).astype(int)  # NaN olanları -1 yapar ve integer'a çevirir


    # Dosyayı kaydetme
    save_to_csv(kadincinayetleri_data, csv_output_file_kadincinayetleriorg, "Updated data has been saved to updated_kadincinayetleriorg.csv")
except Exception as e:
    print(f"Error loading femicide data from kadincinayetleriorg.csv: {e}")
    sys.exit(1)

# Dosyaları yükle
csv_file_anitsayac = "updated_anitsayaci.csv"
csv_file_kadincinayetleriorg = "updated_kadincinayetleriorg.csv"

# Dosyaları oku
df_anitsayac = pd.read_csv(csv_file_anitsayac)
df_kadincinayetleriorg = pd.read_csv(csv_file_kadincinayetleriorg)

# Eksik değerleri doldurma
df_anitsayac = fill_missing_values(df_anitsayac)
df_kadincinayetleriorg = fill_missing_values(df_kadincinayetleriorg)

# Birleştirme işlemi
merged_df_total = merge_records_vectorized(df_anitsayac, df_kadincinayetleriorg)

# Tarihe göre sıralama
merged_df_total = sort_by_date(merged_df_total, 'Date')

# Tüm sütunları "Unknown" olan satırları kaldır
merged_df_total = merged_df_total.dropna(how="all")  # Tüm sütunları boş olan satırları kaldır
merged_df_total = merged_df_total[~(merged_df_total.eq("Unknown").all(axis=1))]

# Son satırı kaldır
merged_df_total = merged_df_total.iloc[:-1]

# # Birebir aynı değerlere sahip satırları bulalım
# duplicated_rows = merged_df_total[merged_df_total.duplicated(keep=False)]

# # Bulunan satırları kullanıcıya göstermek için bir dosyaya kaydedelim
# output_path = "duplicated_rows.csv"
# duplicated_rows.to_csv(output_path, index=False)

# Birleştirilen veriyi kaydet ve ne kadar sürdüğünü ekrana yazdır.
output_file_total = "merged_femicide_df_fixed_turkish.csv"
start_time = time.time()
merged_df_total.to_csv(output_file_total, index=False, encoding="utf-8")
end_time = time.time()
print(f"Merged data saved to {output_file_total}. Time taken: {end_time - start_time} seconds")

import pandas as pd
import numpy as np

def find_similar_rows_fast(df, columns_to_compare, threshold=5):
    """
    En az belirli bir sayıda (threshold) sütunları aynı olan satır çiftlerini hızlıca bulur.
    Belirli sütunlar üzerinde benzerlik kontrolü yapılır.
    """
    df_values = df[columns_to_compare].to_numpy(dtype=str)  # Sadece belirtilen sütunları kontrol et
    similar_rows = []

    num_rows = len(df_values)

    # Satır çiftlerini karşılaştır
    for i in range(num_rows):
        # Diğer satırlarla kıyaslama
        matches = (df_values[i] == df_values).sum(axis=1)  # Her satır için eşleşen sütun sayısını hesapla
        for j in range(i + 1, num_rows):  # Kendisiyle kıyaslamamak için j = i+1
            if matches[j] >= threshold:
                similar_rows.append((i, j, matches[j]))

    return similar_rows

def save_similar_rows_to_csv(df, similar_pairs, output_file="similar_rows.csv"):
    """
    Eşleşen satır çiftlerini bir CSV dosyasına kaydeder.
    """
    rows_to_save = []
    for pair in similar_pairs:
        row1 = df.iloc[pair[0]].to_dict()
        row2 = df.iloc[pair[1]].to_dict()
        rows_to_save.append({
            "Row1_Index": pair[0],
            "Row2_Index": pair[1],
            "Matching_Columns": pair[2],
            "Row1_Details": row1,
            "Row2_Details": row2
        })
    pd.DataFrame(rows_to_save).to_csv(output_file, index=False, encoding="utf-8")
    print(f"Similar rows have been saved to {output_file}")

# Veriyi yükleyin
output_file_total = "merged_femicide_df_fixed_turkish.csv"
df5 = pd.read_csv(output_file_total)

# Benzerlik aranacak sütunlar
columns_to_compare = ["Name", "Surname", "Age", "Date", "City"]

# En az 5 sütunu aynı olan satırları bulun
similar_pairs = find_similar_rows_fast(df5, columns_to_compare, threshold=5)

# Sonuçları bir CSV dosyasına kaydedin
save_similar_rows_to_csv(df5, similar_pairs, output_file="similar_rows_output.csv")
