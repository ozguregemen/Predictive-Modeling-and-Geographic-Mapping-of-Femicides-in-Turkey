import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
import csv
import json
from rapidfuzz import process, fuzz
import sys
import locale
import unicodedata
import seaborn as sns

# ----------------------------------------------- Encoding UTF-8 -----------------------------------------------

try:
    sys.stdout.reconfigure(encoding='utf-8')  
except AttributeError:
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

# ---------------------------------------------- Utility Functions -------------------------------------------

def normalize_city_name(city):
    """Normalize city names by removing unwanted characters and accents, preserving Turkish-specific characters."""
    if not isinstance(city, str):  # Handle non-string inputs gracefully
        return ""
    city = city.strip("{}").strip("'").strip()
    # Normalize accents and preserve Turkish-specific characters
    city = ''.join(c for c in unicodedata.normalize('NFKD', city) if not unicodedata.combining(c))
    return city.title()


# Refine fuzzy matching function
def get_fuzzy_match(city, choices, scorer=fuzz.WRatio, cutoff=60):
    # Use multiple fuzzy scorers to improve accuracy
    match = process.extractOne(city, choices, scorer=scorer)
    if match and match[1] >= cutoff:  # Check if match score exceeds cutoff
        return match[0]  # Return the matched city
    # As a fallback, use partial ratio for looser matching
    match = process.extractOne(city, choices, scorer=fuzz.partial_ratio)
    if match and match[1] >= cutoff:
        return match[0]
    return None  # Return None if no match found


# ---------------------------------------------- Data Loading -----------------------------------------------

# Turkish alphabet for fallback sorting
TURKISH_ALPHABET = "AaBbCcÇçDdEeFfGgĞğHhIıİiJjKkLlMmNnOoÖöPpRrSsŞşTtUuÜüVvYyZz"

def turkish_sort_key(word):
    """Generate a sorting key for Turkish alphabet order."""
    alphabet_dict = {char: index for index, char in enumerate(TURKISH_ALPHABET)}
    return [alphabet_dict.get(char, -1) for char in word]

# Set Turkish locale for sorting or use fallback
try:
    locale.setlocale(locale.LC_ALL, 'tr_TR.UTF-8')
    use_locale_sorting = True
except locale.Error:
    print("Turkish locale not supported. Using fallback sorting.")
    use_locale_sorting = False

# Load JSON data
json_path = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\iller.json"
try:
    with open(json_path, "r", encoding="utf-8") as file:
        city_data = json.load(file)
        print("Successfully loaded city data from JSON.")
    
    # Normalize city names while loading
    cities_from_json = {normalize_city_name(city['il_adi']): city for city in city_data}
    
    # Extract city names directly as normalized keys
    all_cities = list(cities_from_json.keys())

    # Sort cities with locale or fallback
    sorted_cities = sorted(all_cities, key=locale.strxfrm if use_locale_sorting else turkish_sort_key)

except Exception as e:
    print(f"Error loading city data from JSON: {e}")
    sys.exit(1)


# Path to our shapefile path file. 
#shapefile_path = r"C:\Users\ozgur\Desktop\kadın-cinayetlerine-yonelik-universite-tezi\turkey-shapefile"  # Update this

# Load CSV data
try:
    csv_path = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\anitsayaci.csv"
    femicide_data = pd.read_csv(csv_path, encoding='utf-8')
    femicide_data_city = femicide_data['City'].value_counts()
    print("Successfully loaded femicide data from CSV.")
except Exception as e:
    print(f"Error loading femicide data from CSV: {e}")
    sys.exit(1)

# ---------------------------------------------- Data Processing -------------------------------------------------



# Normalize city names in femicide data
femicide_data_city.index = femicide_data_city.index.map(normalize_city_name)
femicide_df = pd.DataFrame({'City': femicide_data_city.index, 'Count': femicide_data_city.values})
femicide_df = femicide_df.groupby('City', as_index=False).sum()

# Normalize and prepare city list from JSON
capitalized_city_series = pd.Series(sorted_cities).map(normalize_city_name)

# Create the result DataFrame
result = pd.DataFrame({'Original City': capitalized_city_series})
result['Matched City'] = result['Original City'].apply(lambda city: get_fuzzy_match(city, femicide_df['City'].tolist()))
result = result.merge(femicide_df, how='left', left_on='Matched City', right_on='City').fillna({'Count': 0})
result = result[['Original City', 'Count', 'Matched City']].astype({'Count': int})
result.index += 1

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

# Normalize manual overrides
manual_overrides = {normalize_city_name(k): normalize_city_name(v) for k, v in manual_overrides.items()}

# Apply manual overrides and remap counts
result['Matched City'] = result['Matched City'].fillna(result['Original City'].map(manual_overrides))
# Ensure unique index by grouping and summing duplicates
femicide_data_city = femicide_data_city.groupby(femicide_data_city.index).sum()

# Map the counts from femicide_data_city to result
result['Count'] = result['Matched City'].map(femicide_data_city).fillna(0).astype(int)


# ---------------------------------------------- Output --------------------------------------------------------

# Display unmatched cities
unmatched = result[result['Matched City'].isnull()]
print("Unmatched cities:", unmatched)

# Display final result
print(result)

# Save result to CSV
result.to_csv("femicide_city_counts.csv", index=False, encoding='utf-8')
print("Result saved to 'femicide_city_counts.csv'.")

# -------------------------------------------- Data Visualization ---------------------------------------------------------


# Sort the data by count for better visualization
result_sorted = result.sort_values(by="Count", ascending=False)

# Set the figure size (adjust for better readability)
plt.figure(figsize=(15, 8))

# Create the vertical bar chart with reversed color gradient
colors = sns.color_palette("Reds", len(result_sorted))[::-1]  # Reverse the color palette
bars = plt.bar(result_sorted['Original City'], result_sorted['Count'], color=colors, edgecolor='black', width=0.6)

# Add annotations for counts with improved positioning and rotation
for bar, count in zip(bars, result_sorted['Count']):
    plt.text(
        bar.get_x() + bar.get_width() / 2,  # Centered horizontally
        bar.get_height() + 5,  # Slightly above the bar with a better margin
        str(count),
        ha='center',
        va='bottom',
        fontsize=8,  # Counts of the femicide by city
        rotation=90  # Rotate the annotations for readability
    )

# Customize the chart
plt.ylabel("Number of Femicides", fontsize=20)
plt.xlabel("Cities in Turkey", fontsize=20)
plt.title("Femicides per City in Turkey (2008-2024)", fontsize=24, weight='bold', pad=24)

# Adjust x-axis ticks and labels for better readability
plt.xticks(rotation=90, fontsize=9, ha='center')  # Rotate and align city labels
plt.yticks(fontsize=10)

# Add grid lines for better comparison
plt.grid(axis='y', linestyle='--', alpha=0.7)

# Expand margins to prevent labels or annotations from being cut off
plt.subplots_adjust(bottom=0.2, top=0.9)

# Show the chart
plt.tight_layout()

try:
    plt.savefig('Femicides_per_City_in_Turkey_2008_2024.png', dpi =300, bbox_inches='tight')
    print("Successfully saved Femicides per City in Turkey (2008-2024) plot as png.")
except Exception as e:
    print(f"Error saving Femicides per City in Turkey (2008-2024) plot as png. : {e}")
    sys.exit(1)

# plt.show()

# -------------------------------------------- Geomapping with Geopandas ------------------------------------------

# try:
#     # Load the shapefile
#     shapefile_path = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\TUR_adm\TUR_adm1.shp"  
#     turkey_map = gpd.read_file(shapefile_path)

#     # Normalize city names in the shapefile for consistent matching
#     turkey_map['NAME_1'] = turkey_map['NAME_1'].str.title()  # Ensure consistent title case
#     result['Original City'] = result['Original City'].str.title()  # Ensure matching format

#     # Merge the shapefile data with your results
#     merged_data = turkey_map.merge(result, left_on='NAME_1', right_on='Original City', how='left')

#     # Fill missing counts with zero (if any city is missing in the result)
#     merged_data['Count'] = merged_data['Count'].fillna(0).astype(int)

#     # Plot the map
#     plt.figure(figsize=(16, 10))
#     ax = merged_data.plot(column='Count', cmap='Reds', linewidth=0.8, edgecolor='black', legend=True, 
#                       legend_kwds={'label': "Number of Femicides", 'orientation': "vertical"})

#     # Customize the plot
#     plt.title("Femicides per City in Turkey (2008-2024)", fontsize=16, weight='bold')
#     ax.set_axis_off()  # Turn off axis
#     plt.tight_layout()

#     # Save the map as a PNG file
#     plt.savefig("femicides_map_turkey.png", dpi=300)

#     # Show the map
#     plt.show()
# except Exception as e:
#     print(f"Error loading shapefile file: {e}")
#     sys.exit(1)

# -------------------------------------------- Geomapping with Geopandas ------------------------------------------

try:
    # Load the shapefile
    shapefile_path = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\TUR_adm\TUR_adm1.shp"
    turkey_map = gpd.read_file(shapefile_path)

    # Ensure the shapefile has a valid CRS
    if turkey_map.crs is None:
        turkey_map.set_crs("EPSG:4326", inplace=True)

    # Normalize city names in the shapefile for consistent matching
    turkey_map['NAME_1'] = turkey_map['NAME_1'].str.title()  # Ensure consistent title case
    result['Original City'] = result['Original City'].str.title()  # Ensure matching format

    # Merge the shapefile data with your results
    merged_data = turkey_map.merge(result, left_on='NAME_1', right_on='Original City', how='left')

    # Fill missing counts with zero (if any city is missing in the result)
    merged_data['Count'] = merged_data['Count'].fillna(0).astype(int)

    # Plot the map (Figure 3)
    plt.figure(figsize=(16, 10))
    ax = merged_data.plot(column='Count', cmap='Reds', linewidth=0.8, edgecolor='black', legend=True, 
                          legend_kwds={'label': "Number of Femicides", 'orientation': "vertical"})

    # Customize the plot
    plt.title("Femicides per City in Turkey (2008-2024)", fontsize=16, weight='bold')
    ax.set_axis_off()  # Turn off axis
    plt.tight_layout()

    # Save the map as a PNG file
    plt.savefig("femicides_map_turkey.png", dpi=300)

    # Show the map
    #plt.show()

except Exception as e:
    print(f"Error loading shapefile or creating map: {e}")
    sys.exit(1)

