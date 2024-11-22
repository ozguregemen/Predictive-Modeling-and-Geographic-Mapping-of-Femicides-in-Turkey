import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
import csv
import json
from rapidfuzz import process, fuzz
import sys
import locale
import unicodedata

def normalize_city_name(city):
    # Remove curly braces and single quotes
    city = city.strip("{}").strip("'").strip()
    # Normalize accents (e.g., 'İzmir' -> 'Izmir')
    city = ''.join(c for c in unicodedata.normalize('NFKD', city) if not unicodedata.combining(c))
    return city.title()  # Convert to title case for consistency

# Refine fuzzy matching function
def get_fuzzy_match(city, choices, scorer=fuzz.WRatio, cutoff=75):
    # Use multiple fuzzy scorers to improve accuracy
    match = process.extractOne(city, choices, scorer=scorer)
    if match and match[1] >= cutoff:  # Check if match score exceeds cutoff
        return match[0]  # Return the matched city
    # As a fallback, use partial ratio for looser matching
    match = process.extractOne(city, choices, scorer=fuzz.partial_ratio)
    if match and match[1] >= cutoff:
        return match[0]
    return None  # Return None if no match found


# Set the locale to Turkish (Turkey)
locale.setlocale(locale.LC_ALL, 'tr_TR.UTF-8')


# Ensure the default encoding is UTF-8
sys.stdout.reconfigure(encoding='utf-8')

turkish_alphabet = "aAbBcÇçDdEeFfGgĞğHhIıİiJjKkLlMmNnOoÖöPpRrSsŞşTtUuÜüVvYyZz"

# Load JSON data
try:
    json_path = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\iller.json" 
    with open(json_path, "r", encoding="utf-8") as file:
        city_data = json.load(file)
        print("Loading operation of the iller.json data (which includes the data of cities of Türkiye) was successfull!")
    # Extract and clean city names from JSON
    cities_from_json = {city['il_adi'].lower(): city for city in city_data}
    # Create a list of all city names
    all_cities = [city_info['il_adi'] for city_info in cities_from_json.values()]
    # Sort the cities using Turkish locale alphabetic rules.
    sorted_cities = sorted(all_cities, key=locale.strxfrm)
    capitalized_city_list = [city.capitalize() for city in all_cities]
except:
    print("Loading operation of the iller.json data (which includes the data of cities of Türkiye) was not successfull!")


# Paths to our files

# Path to our shapefile path file. BURAYA HENÜZ GELMEDİK. ÜÇÜNCÜ KISIMDA.
#shapefile_path = r"C:\Users\ozgur\Desktop\kadın-cinayetlerine-yonelik-universite-tezi\turkey-shapefile"  # Update this


try:
# Path to our CSV file.
    csv_path = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\anitsayaci.csv" 
    femicide_data = pd.read_csv(csv_path, encoding='utf-8')
    femicide_data_city = femicide_data['City'].value_counts()
    capitalized_city_list = pd.Series(capitalized_city_list)
    print("Loading operation of the anitsayaci.csv data (which includes femicide data of Türkiye in 2008-2024) was successfull!")
except:
    print("Loading operation of the anitsayaci.csv data (which includes femicide data of Türkiye in 2008-2024) was not successfull!")

# Ensure both series have uniform case and remove unnecessary spaces

# Normalize femicide_data_city and convert to DataFrame
femicide_data_city.index = femicide_data_city.index.map(normalize_city_name)
# Group by 'Matched City' to aggregate counts for duplicates
femicide_df = pd.DataFrame({'City': femicide_data_city.index, 'Count': femicide_data_city.values})
femicide_df = femicide_df.groupby('City', as_index=False).sum()

# Normalize the 'City' column for consistent matching
femicide_df['City'] = femicide_df['City'].map(normalize_city_name)

capitalized_city_list = capitalized_city_list.str.strip().str.title()
# Normalize capitalized_city_list
capitalized_city_list = capitalized_city_list.map(normalize_city_name)

# Reset index of femicide_data_city to ensure unique indexing
femicide_data_city = femicide_data_city.groupby(femicide_data_city.index).sum()

# Create a DataFrame for capitalized_city_list
result = pd.DataFrame({'City': capitalized_city_list})

# Map the counts from femicide_data_city to capitalized_city_list
result['Count'] = result['City'].map(femicide_data_city).fillna(0).astype(int)

# Display the result
print(result)

# Apply improved fuzzy matching
choices = femicide_df['City'].tolist()
capitalized_city_list_matches = pd.DataFrame({
    'Original City': capitalized_city_list,
    'Matched City': capitalized_city_list.apply(lambda city: get_fuzzy_match(city, choices))
})

# Merge matches with femicide data
result = pd.merge(capitalized_city_list_matches, femicide_df, how='left', left_on='Matched City', right_on='City')
result = result[['Original City', 'Count', 'Matched City']].fillna({'Count': 0}).astype({'Count': int})

# Display unmatched cities for review
unmatched = result[result['Matched City'].isnull()]
# print("Unmatched cities:", unmatched)

# Display final result
print(result)

unmatched = result[result['Matched City'].isnull()]
print("Unmatched cities:")
print(unmatched)

manual_overrides = {
    'adana': 'Adana', 'Adana': 'Adana',
    'adıyaman': 'Adıyaman', 'Adıyaman': 'Adıyaman',
    'afyon': 'Afyonkarahisar', 'Afyon': 'Afyonkarahisar',
    'afyonkarahisar': 'Afyonkarahisar', 'Afyonkarahisar': 'Afyonkarahisar',
    'ağrı': 'Ağrı', 'Ağrı': 'Ağrı',
    'agrı': 'Ağrı', 'Agrı': 'Ağrı',
    'amasya': 'Amasya', 'Amasya': 'Amasya',
    'ankara': 'Ankara', 'Ankara': 'Ankara',
    'ankarae': 'Ankara', 'Ankarae': 'Ankara',
    'antalya': 'Antalya', 'Antalya': 'Antalya',
    'artvin': 'Artvin', 'Artvin': 'Artvin',
    'aydın': 'Aydın', 'Aydın': 'Aydın',
    'ayden': 'Aydın', 'Ayden': 'Aydın',
    'balıkesir': 'Balıkesir', 'Balıkesir': 'Balıkesir',
    'bilecik': 'Bilecik', 'Bilecik': 'Bilecik',
    'bingöl': 'Bingöl', 'Bingöl': 'Bingöl',
    'bingol': 'Bingöl', 'Bingol': 'Bingöl',
    'bitlis': 'Bitlis', 'Bitlis': 'Bitlis',
    'bolu': 'Bolu', 'Bolu': 'Bolu',
    'burdur': 'Burdur', 'Burdur': 'Burdur',
    'bursa': 'Bursa', 'Bursa': 'Bursa',
    'çanakkale': 'Çanakkale', 'Çanakkale': 'Çanakkale',
    'canakkale': 'Çanakkale', 'Canakkale': 'Çanakkale',
    'çankırı': 'Çankırı', 'Çankırı': 'Çankırı',
    'cankırı': 'Çankırı', 'Cankırı': 'Çankırı',
    'çorum': 'Çorum', 'Çorum': 'Çorum',
    'corum': 'Çorum', 'Corum': 'Çorum',
    'denizli': 'Denizli', 'Denizli': 'Denizli',
    'diyarbakır': 'Diyarbakır', 'Diyarbakır': 'Diyarbakır',
    'diyarbakir': 'Diyarbakır', 'Diyarbakir': 'Diyarbakır',
    'düzce': 'Düzce', 'Düzce': 'Düzce',
    'duzce': 'Düzce', 'Duzce': 'Düzce',
    'edirne': 'Edirne', 'Edirne': 'Edirne',
    'elazığ': 'Elazığ', 'Elazığ': 'Elazığ',
    'elazig': 'Elazığ', 'Elazig': 'Elazığ',
    'erzincan': 'Erzincan', 'Erzincan': 'Erzincan',
    'erzurum': 'Erzurum', 'Erzurum': 'Erzurum',
    'eskişehir': 'Eskişehir', 'Eskişehir': 'Eskişehir',
    'eskisehir': 'Eskişehir', 'Eskisehir': 'Eskişehir',
    'gaziantep': 'Gaziantep', 'Gaziantep': 'Gaziantep',
    'giresun': 'Giresun', 'Giresun': 'Giresun',
    'gümüşhane': 'Gümüşhane', 'Gümüşhane': 'Gümüşhane',
    'gumushane': 'Gümüşhane', 'Gumushane': 'Gümüşhane',
    'hakkari': 'Hakkari', 'Hakkari': 'Hakkari',
    'hatay': 'Hatay', 'Hatay': 'Hatay',
    'ığdır': 'Iğdır', 'Iğdır': 'Iğdır',
    'igdir': 'Iğdır', 'Igdir': 'Iğdır',
    'ısparta': 'Isparta', 'Isparta': 'Isparta',
    'istanbul': 'İstanbul', 'Istanbul': 'İstanbul',
    'ıstanboul': 'İstanbul', 'Istanboul': 'İstanbul',
    'izmir': 'İzmir', 'Izmir': 'İzmir',
    'kahramanmaraş': 'Kahramanmaraş', 'Kahramanmaraş': 'Kahramanmaraş',
    'kahramanmaras': 'Kahramanmaraş', 'Kahramanmaras': 'Kahramanmaraş',
    'karabük': 'Karabük', 'Karabük': 'Karabük',
    'karabuk': 'Karabük', 'Karabuk': 'Karabük',
    'karaman': 'Karaman', 'Karaman': 'Karaman',
    'kars': 'Kars', 'Kars': 'Kars',
    'kastamonu': 'Kastamonu', 'Kastamonu': 'Kastamonu',
    'kayseri': 'Kayseri', 'Kayseri': 'Kayseri',
    'kırıkkale': 'Kırıkkale', 'Kırıkkale': 'Kırıkkale',
    'kirikkale': 'Kırıkkale', 'Kirikkale': 'Kırıkkale',
    'kırklareli': 'Kırklareli', 'Kırklareli': 'Kırklareli',
    'kirklareli': 'Kırklareli', 'Kirklareli': 'Kırklareli',
    'kilis': 'Kilis', 'Kilis': 'Kilis',
    'kocaeli': 'Kocaeli', 'Kocaeli': 'Kocaeli',
    'kütahya': 'Kütahya', 'Kütahya': 'Kütahya',
    'kutahya': 'Kütahya', 'Kutahya': 'Kütahya',
    'malatya': 'Malatya', 'Malatya': 'Malatya',
    'manisa': 'Manisa', 'Manisa': 'Manisa',
    'mardin': 'Mardin', 'Mardin': 'Mardin',
    'mersin': 'Mersin', 'Mersin': 'Mersin',
    'muğla': 'Muğla', 'Muğla': 'Muğla',
    'mugla': 'Muğla', 'Mugla': 'Muğla',
    'muş': 'Muş', 'Muş': 'Muş',
    'mus': 'Muş', 'Mus': 'Muş',
    'nevşehir': 'Nevşehir', 'Nevşehir': 'Nevşehir',
    'nevsehir': 'Nevşehir', 'Nevsehir': 'Nevşehir',
    'niğde': 'Niğde', 'Niğde': 'Niğde',
    'nigde': 'Niğde', 'Nigde': 'Niğde',
    'ordu': 'Ordu', 'Ordu': 'Ordu',
    'osmaniye': 'Osmaniye', 'Osmaniye': 'Osmaniye',
    'rize': 'Rize', 'Rize': 'Rize',
    'sakarya': 'Sakarya', 'Sakarya': 'Sakarya',
    'samsun': 'Samsun', 'Samsun': 'Samsun',
    'şanlıurfa': 'Şanlıurfa', 'Şanlıurfa': 'Şanlıurfa',
    'sanliurfa': 'Şanlıurfa', 'Sanliurfa': 'Şanlıurfa',
    'siirt': 'Siirt', 'Siirt': 'Siirt',
    'sinop': 'Sinop', 'Sinop': 'Sinop',
    'sivas': 'Sivas', 'Sivas': 'Sivas',
    'şırnak': 'Şırnak', 'Şırnak': 'Şırnak',
    'sirnak': 'Şırnak', 'Sirnak': 'Şırnak',
    'tekirdağ': 'Tekirdağ', 'Tekirdağ': 'Tekirdağ',
    'tekirdag': 'Tekirdağ', 'Tekirdag': 'Tekirdağ',
    'tokat': 'Tokat', 'Tokat': 'Tokat',
    'trabzon': 'Trabzon', 'Trabzon': 'Trabzon',
    'tunceli': 'Tunceli', 'Tunceli': 'Tunceli',
    'uşak': 'Uşak', 'Uşak': 'Uşak',
    'usak': 'Uşak', 'Usak': 'Uşak',
    'van': 'Van', 'Van': 'Van',
    'yalova': 'Yalova', 'Yalova': 'Yalova',
    'yozgat': 'Yozgat', 'Yozgat': 'Yozgat',
    'zonguldak': 'Zonguldak', 'Zonguldak': 'Zonguldak'
}


# Apply manual overrides
result['Matched City'] = result['Matched City'].fillna(result['Original City'].map(manual_overrides))

# Re-map counts after manual overrides
result['Count'] = result['Matched City'].map(femicide_data_city).fillna(0).astype(int)

# Verify the updated result
print("Unmatched cities after manual overrides:")
print(result[result['Matched City'].isnull()])

# Display final result
print(result)

result.to_csv("femicide_city_counts.csv", index=False)


# Load the CSV file
# try:
#     # Load the entire CSV file
#     femicide_data = pd.read_csv(csv_path, encoding='utf-8')  # Ensure the encoding matches your file
    
#     # Clean the 'City' column.
#     # femicide_data['City'] = (
#     #     femicide_data['City']
#     #     .str.strip("{},'")       # Remove unwanted characters
#     #     .str.capitalize()        # Convert to capitalize for normalization
#     # )
#     femicide_data['City'] = femicide_data['City'].strip("{},'") 
#     femicide_data['City'] = femicide_data['City'].capitalize()
#     femicide_data['City'] = femicide_data['City'].remove('None')

#     # Read a specific column (replace 'ColumnName' with the actual name)
#     specific_column = femicide_data['City']  # Example: Reading the "City" column
#     #specific_column.loc[1:5045] = specific_column.loc[1:5045].apply(fuzzy_correct)
#     print(specific_column.loc[1:5045].value_counts()) #5044 toplam 5046
    
# except Exception as e:
#     print(f"Error reading the CSV file: {e}")


# Path to our CSV file.
csv_path_of_femicide_city_counts = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\femicide_city_counts.csv" 

femicide_city_counts = pd.read_csv(csv_path_of_femicide_city_counts, encoding='utf-8')
# try:
#     femicide_city_counts_counts = femicide_city_counts['Counts'].value_counts()
#     femicide_city_counts_counts.head()
#     print("print(femicide_city_counts_counts) operation was successful.")
# except:
#     print("print(femicide_city_counts_counts) operation was not successful.")

print(femicide_city_counts.to_string())

