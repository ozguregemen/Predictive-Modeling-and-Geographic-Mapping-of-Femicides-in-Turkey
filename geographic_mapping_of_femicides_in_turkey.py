import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import patheffects as PathEffects  # Import PathEffects for text outline
import csv
import json
from rapidfuzz import process, fuzz
import sys
import locale
import unicodedata
import seaborn as sns

# ----------------------------------------------- Encoding UTF-8 ---------------------------------------------

try:
    sys.stdout.reconfigure(encoding='utf-8')  
except AttributeError:
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')



# ---------------------------------------------- Utility Functions -------------------------------------------

def normalize_city_name(city):
    """Normalize city names to prepare them for manual overrides."""
    if not isinstance(city, str):
        return ""
    
    # Strip unnecessary characters and normalize Unicode (e.g., remove combining marks)
    city = city.strip("{}").strip("'").strip()
    city = unicodedata.normalize('NFKC', city)

    # Standardize capitalization (e.g., "iSTANBUL" -> "Istanbul")
    city = city.title()

    # Return the city name as-is to be handled by manual_overrides
    return city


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
    'ığdır': 'Iğdır', 'Iğdır': 'Iğdır', 'Igdir': 'Iğdır', 'İğdır':'Iğdır', 'I\X07Ğdır' : 'Iğdır',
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

# Normalize manual overrides
manual_overrides = {
    normalize_city_name(k): normalize_city_name(v) for k, v in manual_overrides.items()
}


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


# Load CSV data
try:
    csv_path = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\anitsayaci.csv"
    femicide_data = pd.read_csv(csv_path, encoding='utf-8')
    femicide_data_city = femicide_data['City'].value_counts()
    print("Successfully loaded femicide data from CSV.")
except Exception as e:
    print(f"Error loading femicide data from CSV: {e}")
    sys.exit(1)

# ---------------------------------------------- Normalize City Names ---------------------------------------

# Normalize city names in the data
femicide_data['City'] = femicide_data['City'].apply(normalize_city_name)

# Apply manual overrides to map cleaned city names
femicide_data['City'] = femicide_data['City'].replace(manual_overrides)

# Debug unmatched cities after applying overrides
unmatched_cities = set(femicide_data['City']) - set(manual_overrides.values())
if unmatched_cities:
    print(f"Unmatched cities after applying overrides ({len(unmatched_cities)}): {unmatched_cities}")


# Group and count cities after normalization
femicide_data_city = femicide_data['City'].value_counts().reset_index()
femicide_data_city.columns = ['City', 'Count']  # Rename columns for clarity
print("Normalized and grouped city counts:")
print(femicide_data_city.head())

# ---------------------------------------------- Data Processing -------------------------------------------------

# Normalize the city list from JSON for matching
capitalized_city_series = pd.Series(sorted_cities).map(normalize_city_name)

# Match normalized city names with femicide_data_city
result = pd.DataFrame({'Original City': capitalized_city_series})
result['Matched City'] = result['Original City'].apply(
    lambda city: get_fuzzy_match(city, femicide_data_city['City'].tolist())
)

# Debug: Check unmatched cities in the result
unmatched_result_cities = result[result['Matched City'].isnull()]
if not unmatched_result_cities.empty:
    print("Unmatched cities in result after fuzzy matching:", unmatched_result_cities)

# Merge counts into the result DataFrame
result = result.merge(
    femicide_data_city,
    how='left',
    left_on='Matched City',
    right_on='City'
).fillna({'Count': 0}).astype({'Count': int})

# Final result
result = result[['Original City', 'Count', 'Matched City']]
print("Final result with normalized cities and counts:")
print(result.head())

# ---------------------------------------------- Handle Unmatched Cities ------------------------------------------

# Apply manual overrides again for unmatched cities
result['Matched City'] = result['Matched City'].fillna(result['Original City'].map(manual_overrides))

# Debug: Verify any remaining unmatched cities
remaining_unmatched = result[result['Matched City'].isnull()]
if not remaining_unmatched.empty:
    print("Remaining unmatched cities after applying manual overrides:", remaining_unmatched)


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

plt.show()

# -------------------------------------------- Geomapping with Geopandas ------------------------------------------
try:
    # Close any existing figures to avoid duplicates
    plt.close('all')

    # Load the shapefile
    shapefile_path = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\TUR_adm\TUR_adm1.shp"
    turkey_map = gpd.read_file(shapefile_path)

    # Normalize city names in shapefile data and apply manual overrides
    turkey_map['NAME_1'] = turkey_map['NAME_1'].map(normalize_city_name).replace(manual_overrides)

    # Normalize city names in the result DataFrame for consistent matching
    result['Original City'] = result['Original City'].map(normalize_city_name)

    # Debugging: Check unmatched cities between shapefile and result
    unmatched_shapefile = set(turkey_map['NAME_1']) - set(result['Original City'])
    unmatched_result = set(result['Original City']) - set(turkey_map['NAME_1'])

    if unmatched_shapefile:
        print("Cities in shapefile not matched in result:", unmatched_shapefile)
    if unmatched_result:
        print("Cities in result not matched in shapefile:", unmatched_result)

    # Merge the shapefile data with the results
    merged_data = turkey_map.merge(result, left_on='NAME_1', right_on='Original City', how='left')

    # Fill missing counts with zero
    merged_data['Count'] = merged_data['Count'].fillna(0).astype(int)

    # Reproject the geometries to a projected CRS for accurate centroid calculation
    merged_data = merged_data.to_crs(epsg=3857)

    # Create a new figure for the map
    fig, ax = plt.subplots(figsize=(24, 15))

    # Plot the map on the specified axes
    merged_data.plot(
        column='Count', cmap='Reds', linewidth=0.8, edgecolor='black', legend=True,
        legend_kwds={'label': "Number of Femicides", 'orientation': "vertical"}, ax=ax
    )

    # Add annotations (city counts) to the map
    for geom, count in zip(merged_data.geometry, merged_data['Count']):
        if geom.is_empty or geom.centroid.is_empty:
            continue

        # Calculate the centroid for text placement
        x, y = geom.centroid.x, geom.centroid.y

        # Choose text color dynamically based on count
        text_color = 'black'

        # Add annotation with a background box for better visibility
        ax.text(
            x, y, str(count),
            fontsize=6, ha='center', va='center', color=text_color, fontweight='bold',
            bbox=dict(facecolor='gray', edgecolor='black', alpha=0.7, boxstyle='circle,pad=0.3')  # Background box
        )

    # Customize the plot
    ax.set_title("Femicides per City in Turkey (2008-2024)", fontsize=16, weight='bold')
    ax.set_axis_off()  # Turn off axis
    plt.tight_layout()

    # Save the map as a PNG file
    plt.savefig("geographing_mapping_of_femicides_in_turkey_2008_2024.png", dpi=300)

    # Show the map
    plt.show()

except Exception as e:
    print(f"Error loading shapefile file: {e}")
    sys.exit(1)


#------------------------------------ Reading and Classification of Date Data --------------------------------------------

# Clean the 'Date' column
femicide_data['Date'] = femicide_data['Date'].str.strip("{}").str.strip("'")

# Convert the 'Date' column to datetime format and extract the year
femicide_data['Date'] = pd.to_datetime(femicide_data['Date'], format='%d/%m/%Y', errors='coerce')
femicide_data['Year'] = femicide_data['Date'].dt.year

# Remove rows with NaN values in the 'Year' column
femicide_data = femicide_data.dropna(subset=['Year'])

# Convert the 'Year' column to integer for cleaner representation
femicide_data['Year'] = femicide_data['Year'].astype(int)

# Check the cleaned data
print(femicide_data[['Date', 'Year']].head())

# Count the number of femicides per year
femicide_per_year = femicide_data['Year'].value_counts().sort_index()

# Display the counts
print(femicide_per_year)

# -----------------------------------------------Spesific Year -------------------------------------------

# Apply manual_overrides to normalize city names
femicide_data['City'] = femicide_data['City'].str.strip("{}").str.strip("'").str.title().replace(manual_overrides)

# Define the specific year you want to analyze
specific_year = 2023

# Filter the data for the specified year
filtered_data = femicide_data[femicide_data['Year'] == specific_year]

# Group by normalized city names and count occurrences
city_femicide_counts = (
    filtered_data.groupby('City')
    .size()
    .reset_index(name='Femicide Rate')
)

# Normalize city names again to handle any residual issues
city_femicide_counts['City'] = city_femicide_counts['City'].str.title().replace(manual_overrides)

# Group again to merge duplicate entries after normalization
city_femicide_counts = (
    city_femicide_counts.groupby('City', as_index=False)['Femicide Rate']
    .sum()
    .sort_values(by='Femicide Rate', ascending=False)
)

# Print the result
print(f"Femicide rates by city for the year {specific_year}:")
print(city_femicide_counts)

# Save the results to a CSV file
output_file = f"femicide_rates_by_city_2023.csv"
city_femicide_counts.to_csv(output_file, index=False)
print(f"Results saved to {output_file}")


# #----------------------------------- Data Visualization of Femicide Rate of per City Year by Year ------------------------------ 

# Plot the yearly distribution of femicides
plt.figure(figsize=(12, 6))
ax = femicide_per_year.plot(kind='bar', color='darkred', edgecolor='black')

# Add annotations for the number of cases above each bar
for p in ax.patches:
    ax.annotate(
        str(p.get_height()),  # The text to display
        (p.get_x() + p.get_width() / 2., p.get_height()),  # Positioning above the bar
        ha='center', va='bottom', fontsize=10, color='black', weight='bold'
    )

# Customize the plot
plt.title('Yearly Distribution of Femicide Cases (2008-2024)', fontsize=16, weight='bold')
plt.xlabel('Year', fontsize=14)
plt.ylabel('Number of Cases', fontsize=14)
plt.xticks(rotation=45, fontsize=12)
plt.yticks(fontsize=12)
plt.grid(axis='y', linestyle='--', alpha=0.7)

# Save the plot
plt.savefig('femicide_yearly_distribution_with_annotations.png', dpi=300, bbox_inches='tight')

# Show the plot
plt.show()

# --------------------------------- Load Population Data ---------------------------------

# Load the population data from the Excel file
population_file_path = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\nufus_2008-2023.csv"

try:
    # Read the file with the correct delimiter and skip metadata rows
    population = pd.read_csv(
        population_file_path,
        encoding='utf-8',
        skiprows=2,  # Skip the first two metadata rows
        sep=';',  # Use semicolon as the delimiter
        on_bad_lines='skip'  # Skip problematic lines
    )

    # Rename columns to make them more accessible
    population.columns = [col.strip() for col in population.columns]

    # Filter for rows where 'Cinsiyet Sex' is 'Toplam-Total'
    population_filtered = population[
        (population['Cinsiyet Sex'] == 'Toplam-Total') &
        (population['İl Provinces'].notnull())  # Keep valid province rows
    ]

    # Select only relevant columns
    population_filtered = population_filtered[['Yıl Year', 'İl Provinces', 'Toplam Total']]

    # Remove any trailing/leading whitespace in columns
    population_filtered.columns = population_filtered.columns.str.strip()
    population_filtered['İl Provinces'] = population_filtered['İl Provinces'].str.strip()

    # Reset index for cleanliness
    population_filtered.reset_index(drop=True, inplace=True)
    population_filtered.rename(columns={'Yıl Year': 'Year', 'İl Provinces': 'City', 'Toplam Total': 'Nufus'}, inplace=True)
    # Save the cleaned and filtered dataset to a CSV file
    output_file = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\population_2008_2023_cleaned.csv"
    population_filtered.to_csv(output_file, index=False, encoding='utf-8')

    print(f"Population data for all cities between 2008-2023 saved to {output_file}")

except Exception as e:
    print(f"Error loading or processing population data: {e}")

# # -------------------------------------------- Data Preparation --------------------------------------------

# # File paths
# population_file_path = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\population_2008_2023_cleaned.csv"

# # Load the cleaned population data
# try:
#     population_data = pd.read_csv(population_file_path, encoding='utf-8')
#     print("Population data loaded successfully.")
# except Exception as e:
#     print(f"Error loading population data: {e}")
#     exit()

# # Filter the population data for the year 2023
# population_2023 = population_data[population_data['Yıl Year'] == 2023][['İl Provinces', 'Toplam Total']]

# # Normalize city names
# population_2023['İl Provinces'] = population_2023['İl Provinces'].str.strip().str.title()
# result['Original City'] = result['Original City'].str.strip().str.title()

# # Merge femicide counts with population data
# result_with_population = pd.merge(
#     result,
#     population_2023,
#     left_on='Original City',
#     right_on='İl Provinces',
#     how='left'
# )

# # Convert population to numeric and calculate the femicide rate
# result_with_population['Toplam Total'] = result_with_population['Toplam Total'].str.replace(r'[^\d]', '', regex=True).astype(float)
# result_with_population['Femicide Rate'] = (result_with_population['Count'] / result_with_population['Toplam Total']) * 100000

# # Debugging: Check missing population data
# missing_population = result_with_population[result_with_population['Toplam Total'].isnull()]
# if not missing_population.empty:
#     print("The following cities are missing population data:")
#     print(missing_population[['Original City']])


# # -------------------------------------------- Geomapping with Femicide Rates --------------------------------------------

# try:
#     # Close any existing figures to avoid duplicates
#     plt.close('all')

#     # Load the shapefile
#     shapefile_path = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\TUR_adm\TUR_adm1.shp"
#     turkey_map = gpd.read_file(shapefile_path)

#     # Normalize city names in shapefile data and apply manual overrides
#     turkey_map['NAME_1'] = turkey_map['NAME_1'].map(normalize_city_name).replace(manual_overrides)

#     # Merge the shapefile data with the results (using Femicide Rate instead of Count)
#     merged_data = turkey_map.merge(result_with_population, left_on='NAME_1', right_on='Original City', how='left')

#     # Fill missing rates with zero
#     merged_data['Femicide Rate'] = merged_data['Femicide Rate'].fillna(0)

#     # Reproject the geometries to a projected CRS for accurate centroid calculation
#     merged_data = merged_data.to_crs(epsg=3857)

#     # Create a new figure for the map
#     fig, ax = plt.subplots(figsize=(24, 15))

#     # Plot the map on the specified axes using Femicide Rate
#     merged_data.plot(
#         column='Femicide Rate', cmap='Reds', linewidth=0.8, edgecolor='black', legend=True,
#         legend_kwds={'label': "Femicide Rate (per 100,000)", 'orientation': "vertical" }, ax=ax
#     )
#     # Access the colorbar from the figure's axes

#     cbar = ax.get_figure().axes[-1]  # Get the colorbar axis
#     cbar.tick_params(labelsize=14)  # Adjust tick label font size
#     cbar.set_ylabel("Femicide Rate (per 100,000)", fontsize=14, weight='bold')  # Adjust label size and style

#     # Add annotations (femicide rates) to the map
#     for geom, rate in zip(merged_data.geometry, merged_data['Femicide Rate']):
#         if geom.is_empty or geom.centroid.is_empty:
#             continue

#         # Calculate the centroid for text placement
#         x, y = geom.centroid.x, geom.centroid.y

#         # Add annotation with the femicide rate
#         ax.text(
#             x, y, f"{rate:.1f}",
#             fontsize=7, ha='center', va='center', color='black', fontweight='bold',
#             bbox=dict(facecolor='white', edgecolor='black', alpha=0.5, boxstyle='round,pad=0.3')  # Background box
#         )

#     # Customize the plot
#     ax.set_title("Femicide Rate per City in Turkey (2023)", fontsize=20, weight='bold')
#     ax.set_axis_off()  # Turn off axis
#     plt.tight_layout()

#     # Save the map as a PNG file
#     plt.savefig("femicide_rate_map_2023.png", dpi=300)
#     print("Map saved as femicide_rate_map_2023.png")

#     # Show the map
#     plt.show()

# except Exception as e:
#     print(f"Error loading shapefile file: {e}")
#     exit()

# -------------------------------------------- Data Preparation -------------------------------------------- 

# File paths
cleaned_population_file_path = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\population_2008_2023_cleaned.csv"
femicide_rates_file_path = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\femicide_rates_by_city_2023.csv"

# Load the population data
population_data = pd.read_csv(cleaned_population_file_path, encoding='utf-8')
print("Population data loaded successfully.")

# Load the femicide data for 2023
femicide_data = pd.read_csv(femicide_rates_file_path, encoding='utf-8')
print("Femicide data loaded successfully.")

# Step 1: Normalize city names in both datasets
population_data['City'] = population_data['City'].str.strip().str.title()
femicide_data['City'] = femicide_data['City'].str.strip().str.title()

# Step 2: Filter population data for 2023
population_2023 = population_data[population_data['Year'] == 2023][['City', 'Nufus']]

# Debug: Check for missing cities
missing_cities_population = set(femicide_data['City']) - set(population_2023['City'])
if missing_cities_population:
    print("The following cities are missing in the population data:")
    print(missing_cities_population)

# Step 3: Merge population and femicide data
merged_data = pd.merge(
    femicide_data,
    population_2023,
    left_on='City',
    right_on='City',
    how='left'
)

# Debug: Check for unmatched cities after merging
if merged_data['Nufus'].isnull().any():
    print("Some cities are missing population data after merging:")
    print(merged_data[merged_data['Nufus'].isnull()])

# Step 4: Convert population to numeric and calculate femicide rate
merged_data['Nufus'] = merged_data['Nufus'].str.replace(r'[^\d]', '', regex=True).astype(float)
merged_data['Femicide Rate'] = (merged_data['Femicide Rate'] / merged_data['Nufus']) * 100000

# Debug: Check femicide rate calculation
print(merged_data[['City', 'Femicide Rate', 'Nufus']].head())

# -------------------------------------------- Geomapping --------------------------------------------

try:
    # Load the shapefile
    shapefile_path = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\TUR_adm\TUR_adm1.shp"
    turkey_map = gpd.read_file(shapefile_path)

    # Normalize city names in shapefile data
    turkey_map['NAME_1'] = turkey_map['NAME_1'].str.strip().str.title()

    # Merge the shapefile data with the results (using Femicide Rate)
    merged_map_data = turkey_map.merge(merged_data, left_on='NAME_1', right_on='City', how='left')

    # Fill missing rates with zero
    merged_map_data['Femicide Rate'] = merged_map_data['Femicide Rate'].fillna(0)

    # Create a new figure for the map
    fig, ax = plt.subplots(figsize=(24, 15))

    # Plot the map on the specified axes
    merged_map_data.plot(
        column='Femicide Rate', cmap='Reds', linewidth=0.8, edgecolor='black', legend=True,
        legend_kwds={'label': "Femicide Rate (per 100,000)", 'orientation': "vertical"}, ax=ax
    )

    # Adjust colorbar
    cbar = ax.get_figure().axes[-1]
    cbar.tick_params(labelsize=14)
    cbar.set_ylabel("Femicide Rate (per 100,000)", fontsize=14, weight='bold')

    # Add annotations to the map
    for geom, rate in zip(merged_map_data.geometry, merged_map_data['Femicide Rate']):
        if geom.is_empty or geom.centroid.is_empty:
            continue

        # Calculate centroid for text placement
        x, y = geom.centroid.x, geom.centroid.y
        ax.text(
            x, y, f"{rate:.1f}",
            fontsize=7, ha='center', va='center', color='black', fontweight='bold',
            bbox=dict(facecolor='white', edgecolor='black', alpha=0.5, boxstyle='round,pad=0.3')
        )

    # Customize the plot
    ax.set_title("Femicide Rate per City in Turkey (2023)", fontsize=20, weight='bold')
    ax.set_axis_off()
    plt.tight_layout()

    # Save the map
    plt.savefig("femicide_rate_map_2023.png", dpi=300)
    print("Map saved as femicide_rate_map_2023.png")

    # Show the map
    plt.show()

except Exception as e:
    print(f"Error generating the map: {e}")
