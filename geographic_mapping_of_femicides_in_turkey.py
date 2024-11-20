import geopandas as gpd
import pandas as pd
import matplotlib as plt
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
json_path = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\iller.json" 
with open(json_path, "r", encoding="utf-8") as file:
    city_data = json.load(file)


# Extract and clean city names from JSON
cities_from_json = {city['il_adi'].lower(): city for city in city_data}
# Create a list of all city names
all_cities = [city_info['il_adi'] for city_info in cities_from_json.values()]
# Sort the cities using Turkish locale alphabetic rules.
sorted_cities = sorted(all_cities, key=locale.strxfrm)
capitalized_city_list = [city.capitalize() for city in all_cities]

# Paths to our files

# Path to our shapefile path file. BURAYA HENÜZ GELMEDİK. ÜÇÜNCÜ KISIMDA.
#shapefile_path = r"C:\Users\ozgur\Desktop\kadın-cinayetlerine-yonelik-universite-tezi\turkey-shapefile"  # Update this

# Path to our CSV file.
csv_path = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\anitsayaci.csv"  # Update the path if needed

femicide_data = pd.read_csv(csv_path, encoding='utf-8')
femicide_data_city = femicide_data['City'].value_counts()
capitalized_city_list = pd.Series(capitalized_city_list)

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
# print(result)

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
print("Unmatched cities:", unmatched)

# Display final result
print(result)

unmatched = result[result['Matched City'].isnull()]
print("Unmatched cities:")
print(unmatched)

manual_overrides = {
    'Adana': 'Adana',
    'Adıyaman': 'Adıyaman',
    'Afyon': 'Afyonkarahisar',
    'Afyonkarahisar': 'Afyonkarahisar',
    'Ağrı': 'Ağrı',
    'Agrı': 'Ağrı',
    'Amasya': 'Amasya',
    'Ankara': 'Ankara',
    'Ankarae': 'Ankara',
    'Antalya': 'Antalya',
    'Artvin': 'Artvin',
    'Aydın': 'Aydın',
    'Ayden': 'Aydın',
    'Balıkesir': 'Balıkesir',
    'Bilecik': 'Bilecik',
    'Bingöl': 'Bingöl',
    'Bingol': 'Bingöl',
    'Bitlis': 'Bitlis',
    'Bolu': 'Bolu',
    'Burdur': 'Burdur',
    'Bursa': 'Bursa',
    'Çanakkale': 'Çanakkale',
    'Canakkale': 'Çanakkale',
    'Çankırı': 'Çankırı',
    'Cankırı': 'Çankırı',
    'Çorum': 'Çorum',
    'Corum': 'Çorum',
    'Denizli': 'Denizli',
    'Diyarbakır': 'Diyarbakır',
    'Diyarbakir': 'Diyarbakır',
    'Düzce': 'Düzce',
    'Duzce': 'Düzce',
    'Edirne': 'Edirne',
    'Elazığ': 'Elazığ',
    'Elazig': 'Elazığ',
    'Erzincan': 'Erzincan',
    'Erzurum': 'Erzurum',
    'Eskişehir': 'Eskişehir',
    'Eskisehir': 'Eskişehir',
    'Gaziantep': 'Gaziantep',
    'Giresun': 'Giresun',
    'Gümüşhane': 'Gümüşhane',
    'Gumushane': 'Gümüşhane',
    'Hakkari': 'Hakkari',
    'Hatay': 'Hatay',
    'Iğdır': 'Iğdır',
    'Igdir': 'Iğdır',
    'Isparta': 'Isparta',
    'İstanbul': 'İstanbul',
    'Istanbul': 'İstanbul',
    'Istanboul': 'İstanbul',
    'İzmir': 'İzmir',
    'Izmir': 'İzmir',
    'Kahramanmaraş': 'Kahramanmaraş',
    'Kahramanmaras': 'Kahramanmaraş',
    'Karabük': 'Karabük',
    'Karabuk': 'Karabük',
    'Karaman': 'Karaman',
    'Kars': 'Kars',
    'Kastamonu': 'Kastamonu',
    'Kayseri': 'Kayseri',
    'Kırıkkale': 'Kırıkkale',
    'Kirikkale': 'Kırıkkale',
    'Kırklareli': 'Kırklareli',
    'Kirklareli': 'Kırklareli',
    'Kilis': 'Kilis',
    'Kocaeli': 'Kocaeli',
    'Kütahya': 'Kütahya',
    'Kutahya': 'Kütahya',
    'Malatya': 'Malatya',
    'Manisa': 'Manisa',
    'Mardin': 'Mardin',
    'Mersin': 'Mersin',
    'Muğla': 'Muğla',
    'Mugla': 'Muğla',
    'Muş': 'Muş',
    'Mus': 'Muş',
    'Nevşehir': 'Nevşehir',
    'Nevsehir': 'Nevşehir',
    'Niğde': 'Niğde',
    'Nigde': 'Niğde',
    'Ordu': 'Ordu',
    'Osmaniye': 'Osmaniye',
    'Rize': 'Rize',
    'Sakarya': 'Sakarya',
    'Samsun': 'Samsun',
    'Şanlıurfa': 'Şanlıurfa',
    'Sanliurfa': 'Şanlıurfa',
    'Siirt': 'Siirt',
    'Sinop': 'Sinop',
    'Sivas': 'Sivas',
    'Şırnak': 'Şırnak',
    'Sirnak': 'Şırnak',
    'Tekirdağ': 'Tekirdağ',
    'Tekirdag': 'Tekirdağ',
    'Tokat': 'Tokat',
    'Trabzon': 'Trabzon',
    'Tunceli': 'Tunceli',
    'Uşak': 'Uşak',
    'Usak': 'Uşak',
    'Van': 'Van',
    'Yalova': 'Yalova',
    'Yozgat': 'Yozgat',
    'Zonguldak': 'Zonguldak'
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

# print(fuzz.ratio("fuzzy wuzzy was a bear", "wuzzy fuzzy was a bear")) # fuzzywuzzy için deneme satırı


