import pandas as pd
import sys
import codecs
import unicodedata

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

def split_name_column(df):
    """
    Name sütununu First Name ve Last Name sütunlarına ayırır.
    """
    df[['Name', 'Surname']] = df['Name'].apply(
        lambda x: pd.Series(extract_name_parts(x))
    )
    return df

def resolve_last_name(row1, row2):
    """
    Daha uzun karaktere sahip soyisim bilgisini seçer.
    """
    _, last_name1 = extract_name_parts(row1["Name"])
    _, last_name2 = extract_name_parts(row2["Name"])

    if not last_name1:  # Eğer row1'de soyisim eksikse
        return last_name2
    if not last_name2:  # Eğer row2'de soyisim eksikse
        return last_name1

    # Daha uzun olanı tercih et
    if len(last_name1) >= len(last_name2):
        return last_name1
    return last_name2

def reorder_columns(df):
    """
    DataFrame sütunlarını yeniden sıralar.
    """
    columns = ['Name', 'Surname', 'Age', 'City', 'Date', 'Reason', 'Relation with murderer', 'Method of killing', 'Murderer status']
    return df[columns]

# Dosya yolları
csv_input_file_1 = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\listedeneme_3.csv"
csv_input_file_2 = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\listedeneme_4.csv"
csv_output_file_1 = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\updated_listedeneme_3.csv"
csv_output_file_2 = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\updated_listedeneme_4.csv"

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
