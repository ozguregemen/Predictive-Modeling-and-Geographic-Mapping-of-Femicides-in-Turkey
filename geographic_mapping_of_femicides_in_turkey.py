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

def fuzzy_match_city(city_name):
    # Perform fuzzy matching and handle cases where no match is found
    result = process.extractOne(city_name, cities_from_json.keys(), score_cutoff=80)
    if result:
        best_match, score = result
        return cities_from_json[best_match]  # Return the matched city data
    else:
        return None  # Return None if no match is found

# Load JSON data
json_path = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\iller.json" 
with open(json_path, "r", encoding="utf-8") as file:
    city_data = json.load(file)

# Extract and clean city names from JSON
cities_from_json = {city['il_adi'].lower(): city for city in city_data}

# Create a list of all city names
all_cities = [city_info['il_adi'] for city_info in cities_from_json.values()]

# Sort the cities using Turkish locale rules
sorted_cities = sorted(all_cities, key=locale.strxfrm)

# Print the sorted list
#print(sorted_cities)

sorted_cities_capitalizer = [city.capitalize() for city in all_cities]
print(sorted_cities_capitalizer)

# Paths to our files

# Path to our shapefile path file.
#shapefile_path = r"C:\Users\ozgur\Desktop\kadın-cinayetlerine-yonelik-universite-tezi\turkey-shapefile"  # Update this

# Path to our CSV file.
csv_path = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\anitsayaci.csv"  # Update the path if needed

# Load the CSV file
try:
    # Load the entire CSV file
    femicide_data = pd.read_csv(csv_path, encoding='utf-8')  # Ensure the encoding matches your file

    # Display available columns
    print("Available columns in the CSV:", femicide_data.columns)

    # Clean the 'City' column
    femicide_data['City'] = (
        femicide_data['City']
        .str.strip("{},'")  # Remove unwanted characters
        .str.capitalize()        # Convert to capitalize for normalization
    )

    # Count occurrences of each city
    city_counts = femicide_data['City'].value_counts()

    # Filter only valid Turkish cities
    # List of Turkish cities (Capitalize)
    # Filter and sort city counts
    filtered_city_counts = city_counts[city_counts.index.isin(sorted_cities_capitalizer)].sort_values(ascending=False)

    # Display the result
    print("\nCity Counts (Filtered and Sorted):")
    print(filtered_city_counts)


    # # Read a specific column (replace 'ColumnName' with the actual name)
    # specific_column = femicide_data['City']  # Example: Reading the "City" column
    # print(specific_column.loc[2:5044]) #5044 toplam 5046
except Exception as e:
    print(f"Error reading the CSV file: {e}")

# # Display the counts
# print(city_counts)

print(fuzz.ratio("fuzzy wuzzy was a bear", "wuzzy fuzzy was a bear"))

# # Apply the fuzzy matching function
# femicide_data['Matched_City'] = femicide_data['City'].apply(fuzzy_match_city())

# # Separate matched and unmatched cities
# matched_cities = femicide_data[femicide_data['Matched_City'].notnull()]
# unmatched_cities = femicide_data[femicide_data['Matched_City'].isnull()]

# # Display results
# print("Matched Cities:")
# print(matched_cities[['City', 'Matched_City']].head())

# print("\nUnmatched Cities:")
# print(unmatched_cities['City'].value_counts())


# femicide_data['Matched_City'] = femicide_data['City'].apply(fuzzy_match_city())

# matched_cities.to_csv("matched_cities.csv", index=False, encoding='utf-8')
# unmatched_cities.to_csv("unmatched_cities.csv", index=False, encoding='utf-8')

# unmatched_cities[['City']].to_csv('unmatched_cities.csv', index=False, encoding='utf-8')

# result = process.extractOne('City', cities_from_json.keys(), score_cutoff=80)
# print(result)  # Inspect the structure of the result

# # Debugging: Print the result of process.extractOne
# city_name = "Ankara"  # Replace with an actual city name from your data
# result = process.extractOne(city_name, cities_from_json.keys(), score_cutoff=80)
# print(result)