import geopandas as gpd
import pandas as pd
import matplotlib as plt
import csv
import json
from rapidfuzz import process, fuzz
import sys
import locale

# Set the locale to Turkish (Turkey)
locale.setlocale(locale.LC_ALL, 'tr_TR.UTF-8')


# Ensure the default encoding is UTF-8
sys.stdout.reconfigure(encoding='utf-8')

turkish_alphabet = "aAbBcÇçDdEeFfGgĞğHhIıİiJjKkLlMmNnOoÖöPpRrSsŞşTtUuÜüVvYyZz"

def turkish_sort_key(word):
    return [turkish_alphabet.index(char) for char in word]

# Bu fonksiyonla ilgili bir hata var.
def fuzzy_correct(value):
    match, score = process.extractOne(value.capitalize().strip(), capitalized_city_list)
    if score > 80:  
        return match
    return value.capitalize().strip()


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
print(capitalized_city_list)

# Paths to our files

# Path to our shapefile path file. BURAYA HENÜZ GELMEDİK. ÜÇÜNCÜ KISIMDA.
#shapefile_path = r"C:\Users\ozgur\Desktop\kadın-cinayetlerine-yonelik-universite-tezi\turkey-shapefile"  # Update this

# Path to our CSV file.
csv_path = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\anitsayaci.csv"  # Update the path if needed

# Load the CSV file
try:
    # Load the entire CSV file
    femicide_data = pd.read_csv(csv_path, encoding='utf-8')  # Ensure the encoding matches your file
    print(femicide_data['City'].head(200))
    
    femicide_data['City'] = femicide_data['City'].apply(fuzzy_correct)
    city_counts = femicide_data['City'].value_counts()


    print(femicide_data['City'].value_counts())
    # Count occurrences of each city
    # city_counts = femicide_data['City'].value_counts()

    filtered_city_counts = city_counts[femicide_data.index.isin(capitalized_city_list)].sort_values(ascending=False)
    # Display the result
    print("\nCity Counts (Filtered and Sorted):")
    print(filtered_city_counts)

except Exception as e:
    print(f"Error reading the CSV file: {e}")

print(fuzz.ratio("fuzzy wuzzy was a bear", "wuzzy fuzzy was a bear")) # fuzzywuzzy için deneme satırı
