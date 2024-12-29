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

# def split_name_column(df):
#     """
#     Name sütununu First Name ve Last Name sütunlarına ayırır.
#     """
#     df[['Name', 'Surname']] = df['Name'].apply(
#         lambda x: pd.Series(extract_name_parts(x))
#     )
#     return df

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

# def names_match_vectorized(df1, df2, name_column="Name", surname_column="Surname"):
#     """
#     İsim ve soyisim eşleşmesini vektörel olarak kontrol eder.
#     """
#     df1_names = df1[name_column].str[0].fillna("")  # İlk harfi al
#     df2_names = df2[name_column].str[0].fillna("")
    
#     df1_surnames = df1[surname_column].fillna("")
#     df2_surnames = df2[surname_column].fillna("")
    
#     # İsim baş harfi eşleşmesi
#     name_matches = df1_names.values[:, None] == df2_names.values

#     # Soyisim eşleşmesini kontrol etmeden önce boş soyadını kontrol et
#     surname_matches = [
#         [
#             s1 == s2 or 
#             (len(s1) == 2 and s1[1] == "." and len(s2) > 0 and s1[0] == s2[0])
#             if len(s1) > 1 else False  # Eğer s1 uzunluğu uygunsa kontrol et
#             for s2 in df2_surnames
#         ]
#         for s1 in df1_surnames
#     ]

#     surname_matches = pd.DataFrame(surname_matches, index=df1.index, columns=df2.index).values
#     return name_matches & surname_matches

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



# def merge_records_vectorized(df1, df2, date_column="Date"):
#     """Optimize edilmiş birleştirme işlemi."""
#     df1_start, df1_end = date_within_tolerance_vectorized(df1, df2, date_column)
    
#     name_matches = names_match_vectorized(df1, df2)  # İsim eşleşmeleri

#     merged_records = []
#     matched_indices = set()

#     for idx1, (start, end) in enumerate(zip(df1_start, df1_end)):
#         date_matches = (df2[date_column] >= start) & (df2[date_column] <= end)
#         # Burada iloc yerine direkt numpy indekslemesi kullanılacak
#         matches = df2[date_matches & name_matches[idx1]]

#         if not matches.empty:
#             for idx2, row2 in matches.iterrows():
#                 if idx2 not in matched_indices:
#                     merged_row = df1.iloc[idx1].combine_first(row2)
#                     merged_records.append(merged_row)
#                     matched_indices.add(idx2)
#                     break
#         else:
#             merged_records.append(df1.iloc[idx1])

#     for idx2, row2 in df2.iterrows():
#         if idx2 not in matched_indices:
#             merged_records.append(row2)

#     return pd.DataFrame(merged_records)

def merge_records_vectorized(df1, df2, date_column="Date"):
    """Optimize edilmiş birleştirme işlemi."""
    df1_start, df1_end = date_within_tolerance_vectorized(df1, df2, date_column)
    
    name_matches = names_match_vectorized(df1, df2)  # İsim eşleşmeleri

    merged_records = []
    matched_indices = set()

    for idx1, (start, end) in enumerate(zip(df1_start, df1_end)):
        date_matches = (df2[date_column] >= start) & (df2[date_column] <= end)
        matches = df2[date_matches & name_matches[idx1]]

        if not matches.empty:
            for idx2, row2 in matches.iterrows():
                if idx2 not in matched_indices:
                    merged_row = df1.iloc[idx1].combine_first(row2)

                    # Yaş karşılaştırma ve doğru değeri seçme
                    merged_row["Age"] = resolve_age(merged_row["Age"], row2["Age"])

                    merged_records.append(merged_row)
                    matched_indices.add(idx2)
                    break
        else:
            merged_records.append(df1.iloc[idx1])

    for idx2, row2 in df2.iterrows():
        if idx2 not in matched_indices:
            row2["Age"] = resolve_age("Unknown", row2["Age"])  # Eksik değeri tamamla
            merged_records.append(row2)

    return pd.DataFrame(merged_records)


# Dosya yolları
csv_input_file_1 = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\listedeneme_3.csv"
csv_input_file_2 = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\listedeneme_4.csv"
csv_input_file_3 = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\anitsayaci.csv"
csv_input_file_4 = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\kadincinayetleriorg.csv"
csv_output_file_1 = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\updated_listedeneme_3.csv"
csv_output_file_2 = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\updated_listedeneme_4.csv"
csv_output_file_3 = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\updated_anitsayaci.csv"
csv_output_file_4 = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\updated_kadincinayetleriorg.csv"

# listedeneme_3.csv dosyasını yükle
try:
    anitsayaci_data_kesit = pd.read_csv(csv_input_file_1, encoding='utf-8')
    print("Successfully loaded femicide data from listedeneme_3.csv")

    # Satırlardaki süslü parantez, kesme işareti vb. bilgileri kaldırma.
    anitsayaci_data_kesit = clean_columns(anitsayaci_data_kesit)

    # Name ve Surname sütunlarını ayırma.
    anitsayaci_data_kesit = split_name_column(anitsayaci_data_kesit)

    # Şehir isimlerini normalize etme.
    anitsayaci_data_kesit = apply_normalization(anitsayaci_data_kesit, 'City')

    # İstenmeyen sütunları kaldırma.
    anitsayaci_data_kesit.drop(anitsayaci_data_kesit.columns[[6]], axis=1, inplace=True)

    # Tarihe göre sıralama
    anitsayaci_data_kesit = sort_by_date(anitsayaci_data_kesit, 'Date')

    # Sütunları sıralama.
    anitsayaci_data_kesit = reorder_columns(anitsayaci_data_kesit)

    # Dosyayı kaydetme.
    save_to_csv(anitsayaci_data_kesit, csv_output_file_1, "Updated data has been saved to updated_listedeneme_3.csv.")
except Exception as e:
    print(f"Error loading femicide data from listedeneme_3.csv: {e}")
    sys.exit(1)

# listedeneme_4.csv dosyasını yükle
try:
    kadincinayetleri_data_kesit = pd.read_csv(csv_input_file_2, encoding='utf-8')
    print("Successfully loaded femicide data from listedeneme_4.csv")
    kadincinayetleri_data_kesit = clean_columns(kadincinayetleri_data_kesit)
    
    # Sütun isimlerini doğru bir şekilde ayarlıyoruz
    kadincinayetleri_data_kesit = kadincinayetleri_data_kesit.rename(columns={
        kadincinayetleri_data_kesit.columns[1]: 'Name',
        kadincinayetleri_data_kesit.columns[2]: 'Age',
        kadincinayetleri_data_kesit.columns[3]: 'Date',
        kadincinayetleri_data_kesit.columns[4]: 'District',
        kadincinayetleri_data_kesit.columns[5]: 'City',
        kadincinayetleri_data_kesit.columns[6]: 'Relation with murderer',
        kadincinayetleri_data_kesit.columns[7]: 'Reason'
    })
    
    # Gereksiz sütunları kaldırma
    kadincinayetleri_data_kesit.drop(kadincinayetleri_data_kesit.columns[[0, 4]], axis=1, inplace=True)

    # Yeni sütunlar ekleme
    kadincinayetleri_data_kesit['Method of killing'] = 'Unknown' 
    kadincinayetleri_data_kesit['Murderer status'] = 'Unknown'

    # Tarihe göre sıralama
    kadincinayetleri_data_kesit = sort_by_date(kadincinayetleri_data_kesit, 'Date')

    # Name ve Surname sütunlarını ayırma
    kadincinayetleri_data_kesit = split_name_column(kadincinayetleri_data_kesit)
    
    # Şehir isimlerini normalize etme
    kadincinayetleri_data_kesit = apply_normalization(kadincinayetleri_data_kesit, 'City')
    
    # Sütunları sıralama
    kadincinayetleri_data_kesit = reorder_columns(kadincinayetleri_data_kesit)
    
    # Dosyayı kaydetme
    save_to_csv(kadincinayetleri_data_kesit, csv_output_file_2, "Updated data has been saved to updated_listedeneme_4.csv.")
except Exception as e:
    print(f"Error loading femicide data from listedeneme_4.csv: {e}")
    sys.exit(1)

# anitsayaci.csv dosyasını yükle
try:
    anitsayaci_data = pd.read_csv(csv_input_file_3, encoding='utf-8')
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
    save_to_csv(anitsayaci_data, csv_output_file_3, "Updated data has been saved to updated_anitsayaci.csv")
except Exception as e:
    print(f"Error loading femicide data from anitsayaci.csv: {e}")
    sys.exit(1)

# kadincinayetleriorg.csv dosyasını yükle
try:
    kadincinayetleri_data = pd.read_csv(csv_input_file_4, encoding='utf-8')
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
    save_to_csv(kadincinayetleri_data, csv_output_file_4, "Updated data has been saved to updated_kadincinayetleriorg.csv")
except Exception as e:
    print(f"Error loading femicide data from kadincinayetleriorg.csv: {e}")
    sys.exit(1)

# -------------------------------------------------------------------------------------------------------------

# Dosyaları yükle
csv_file_3 = "updated_listedeneme_3.csv"
csv_file_4 = "updated_listedeneme_4.csv"

df1 = pd.read_csv(csv_file_3)
df2 = pd.read_csv(csv_file_4)

# Birleştirme işlemi
merged_df = merge_records_vectorized(df1, df2)

# Tarihe göre sıralama
merged_df = sort_by_date(merged_df, 'Date')

# Birleştirilen veriyi kaydet
output_file = "merged_listedeneme.csv"
merged_df.to_csv(output_file, index=False, encoding="utf-8")
print(f"Merged data has been saved to {output_file}.")

# ---------------------------------------------------------------------------------------------------------------------

# Dosyaları yükle
csv_file_anitsayac = "updated_anitsayaci.csv"
csv_file_kadincinayetleriorg = "updated_kadincinayetleriorg.csv"

# Dosyaları oku
df_anitsayac = pd.read_csv(csv_file_anitsayac)
df_kadincinayetleriorg = pd.read_csv(csv_file_kadincinayetleriorg)

# Birleştirme işlemi
merged_df_total = merge_records_vectorized(df_anitsayac, df_kadincinayetleriorg)

# Tarihe göre sıralama
merged_df_total = sort_by_date(merged_df_total, 'Date')

# Birleştirilen veriyi kaydet ve ne kadar sürdüğünü ekrana yazdır.
output_file_total = "merged_femicide_df_deneme.csv"
start_time = time.time()
merged_df_total.to_csv(output_file_total, index=False, encoding="utf-8")
end_time = time.time()
print(f"Merged data saved to {output_file_total}. Time taken: {end_time - start_time} seconds")

