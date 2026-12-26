# Importing necessary libraries for data analysis, visualization, and processing.

import geopandas as gpd                 # For working with geospatial data and performing geographic operations.
import pandas as pd                     # For data manipulation and analysis.
import matplotlib.pyplot as plt         # For creating static, interactive, and animated visualizations.
import json                             # For handling JSON data structures.
import sys                              # For performing fast and efficient string matching and similarity comparisons.
import locale                           # For localization and formatting settings (e.g., numbers, currencies, and dates).
import seaborn as sns                   # For creating attractive and informative statistical graphics.

# ----------------------------------------------- Encoding UTF-8 ---------------------------------------------
# Configure the standard output to support UTF-8 encoding.
# This ensures correct display of characters like Turkish letters.
try:
    sys.stdout.reconfigure(encoding='utf-8')  
except AttributeError:
    # Fallback for Python versions that do not support reconfigure.
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

# Define the Turkish alphabet for custom operations such as sorting or filtering.
TURKISH_ALPHABET = "AaBbCcÇçDdEeFfGgĞğHhIıİiJjKkLlMmNnOoÖöPpRrSsŞşTtUuÜüVvYyZz"

# Set Turkish locale for sorting or use fallback
try:
    locale.setlocale(locale.LC_ALL, 'tr_TR.UTF-8')      # Set Turkish locale.
    use_locale_sorting = True                           # Indicate that locale-based sorting is enabled.
except locale.Error:
    # If Turkish locale is not supported, fall back to default sorting behavior.
    print("Turkish locale not supported. Using fallback sorting.")
    use_locale_sorting = False                          # Indicate that locale-based sorting is disabled.
# ------------------------------------------- City Mapping -------------------------------------------------------
city_mapping = {
    # Standard city mappings 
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
    'hakkari': 'Hakkari', 'Hakkari': 'Hakkari', 'Hakkâri' : 'Hakkari',
    'hatay': 'Hatay', 'Hatay': 'Hatay',
    'ığdır': 'Iğdır', 'Iğdır': 'Iğdır', 'Igdir': 'Iğdır', 'İğdır':'Iğdır', 'Iğdır' : 'Iğdır',
    'ısparta': 'Isparta', 'Isparta': 'Isparta', 'İsparta' : 'Isparta', 'Eğirdir' : 'Isparta',
    'istanbul': 'İstanbul', 'Istanbul': 'İstanbul', 'Sultangazi': 'İstanbul', 'Tuzla': 'İstanbul',
    'İsstanbul' : 'İstanbul', 'Küçükçekmece': 'İstanbul', 'Arnavutköy' : 'İstanbul', 'Silivri' : 'İstanbul', 'Maltepe' : 'İstanbul',
    'izmir': 'İzmir', 'Izmir': 'İzmir', 'Çiğli' : 'İzmir', 'Torbalı' : 'İzmir', 'Buca' : 'İzmir', 
    'Ödemiş' : 'İzmir', 'İzmi̇R' : 'İzmir', "'İzmi̇r'" : 'İzmir', 'İzmir' : 'İzmir',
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

city_mappping = {k: v for k, v in city_mapping.items()}
# -------------------------------------- Defining the Necessary Functions ----------------------------------
def process_dates(data, date_col, format='%d/%m/%Y'):
    data[date_col] = pd.to_datetime(data[date_col], format=format, errors='coerce')
    data['Year'] = data[date_col].dt.year
    return data.dropna(subset=['Year']).astype({'Year': int})
# -------------------------------------------- Load Data -----------------------------------------------------
# Define the path to the GeoJSON file containing city data.
geojson_path = "tr-cities-utf8.json"

try:
    # Open and read the GeoJSON file to load city data.
    with open(geojson_path, "r", encoding="utf-8") as file:
        city_data = json.load(file)     # Parse the JSON data.
        print("Successfully loaded city data from tr-cities-utf8.json.")
    
    # Create a dictionary of city names mapped to their respective GeoJSON features.
    cities_from_json = {feature['properties']['name']: feature for feature in city_data['features']}
    
    # Extract and normalize all city names into a list of keys.
    all_cities = list(cities_from_json.keys())
except Exception as e:
    # Handle errors that occur during file reading or parsing.
    print(f"Error loading city data from JSON: {e}")
    sys.exit(1)     # Exit the program if an error occurs.

# Load the merged dataset. Only the City and Date columns are used here.
try:
    # Define the path to the CSV file.
    csv_path = "merged_femicide_df_fixed_turkish.csv"

    # Read the CSV file into a DataFrame with UTF-8 encoding.
    femicide_data = pd.read_csv(csv_path, encoding='utf-8')

    # Count the occurrences of each city in the "City" column for analysis.
    femicide_data_city = femicide_data['City'].value_counts()

    # Confirm successful loading of the data.
    print("Successfully loaded femicide data from CSV.")
except Exception as e:
    # Handle errors during file reading, such as missing file or encoding issues.
    print(f"Error loading femicide data from CSV: {e}")
    sys.exit(1)     # Exit the program if an error occurs.

# ---------------------------------------------- Normalize City Names ---------------------------------------
# Debug unmatched cities after applying city_mapping
unmatched_cities = set(femicide_data['City']) - set(city_mapping.values())
if unmatched_cities:
    print(f"Unmatched cities after applying city_mapping ({len(unmatched_cities)}): {unmatched_cities}")

# Group and count cities after normalization
femicide_data_city = femicide_data['City'].value_counts().reset_index()
femicide_data_city.columns = ['City', 'Count']  # Rename columns for clarity
# print("Normalized and grouped city counts:")
# print(femicide_data_city.head())

# ---------------------------------------------- Data Processing -------------------------------------------------

result = pd.DataFrame({'Original City': all_cities})
result['Matched City'] = result['Original City']

# Merge counts into the result DataFrame
result = result.merge(
    femicide_data_city,
    how='left',
    left_on='Matched City',
    right_on='City'
).fillna({'Count': 0}).astype({'Count': int})

# Final result
result = result[['Original City', 'Count', 'Matched City']]
# print("Final result with normalized cities and counts:")
# print(result.head())
# ---------------------------------------------- Handle Unmatched Cities ------------------------------------------

# Apply city_mapping again for unmatched cities
result['Matched City'] = result['Matched City'].fillna(result['Original City'].map(city_mapping))

# Debug: Verify any remaining unmatched cities
remaining_unmatched = result[result['Matched City'].isnull()]
if not remaining_unmatched.empty:
    print("Remaining unmatched cities after applying city_mapping:", remaining_unmatched)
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
try:
    # Close any existing figures to avoid duplicates
    plt.close('all')

    # Read the GeoJSON file to apply geographic coordinates.
    turkey_map = gpd.read_file(geojson_path)

    # Normalize city names in GeoJSON data
    turkey_map['City'] = turkey_map['name'].replace(city_mapping)

    # Merge the GeoJSON data with the results
    merged_data = turkey_map.merge(result, left_on='City', right_on='Original City', how='left')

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
    # plt.show()
except Exception as e:
    print(f"Error loading shapefile file: {e}")
    sys.exit(1)
#------------------------------------ Reading and Classification of Date Data --------------------------------------------
try:
    # Process the 'Date' column to extract the 'Year' information.
    femicide_data = process_dates(femicide_data, 'Date')
except Exception as e:
    # Handle errors that occur during the processing of the 'Date' column.
    print(f"Error processing 'Date' column to extract 'Year': {e}")
    exit()  # Exit the program if an error occurs.

# Count the number of femicide cases for each year and sort the results by year.
femicide_per_year = femicide_data['Year'].value_counts().sort_index()
# ----------------------------------------------- Femicide Count by per City for All Years -------------------------------------------

for year in range(2008, 2024):  # Iterate through the years 2008–2023
    # print(f"Processing femicide data for the year {year}...")
    try:
        # Filter data for the current year
        filtered_data = femicide_data[femicide_data['Year'] == year]

        # Group by city and count occurrences
        city_femicide_counts = (
            filtered_data.groupby('City')
            .size()
            .reset_index(name='Femicide Count')
        )

        # Add the year column
        city_femicide_counts['Year'] = year

        # Append to the combined DataFrame
        if 'all_years_data' not in locals():
            all_years_data = city_femicide_counts
        else:
            all_years_data = pd.concat([all_years_data, city_femicide_counts], ignore_index=True)

    except Exception as e:
        print(f"Error processing data for the year {year}: {e}")

output_combined_file = "femicide_count_by_city_all_years.csv"
all_years_data.to_csv(output_combined_file, index=False, encoding='utf-8')
# print(f"Combined data for all years saved to {output_combined_file}")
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
# plt.show()
# --------------------------------- Load Population Data ---------------------------------

# Population data source: TUIK
# Load the population data from the Excel file. 
population_file_path = "tuik_population_data_2008-2023.csv"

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
    output_file = "population_data_2008-2023_cleaned.csv"
    population_filtered.to_csv(output_file, index=False, encoding='utf-8')

    # print(f"Population data for all cities between 2008-2023 saved to {output_file}")

except Exception as e:
    print(f"Error loading or processing population data: {e}")


# Load population and femicide data
population_file_path = "population_data_2008-2023_cleaned.csv"
femicide_file_path = "femicide_count_by_city_all_years.csv"

population_data = pd.read_csv(population_file_path, encoding='utf-8')
femicide_data = pd.read_csv(femicide_file_path, encoding='utf-8')

# Clean and normalize population data
population_data['Nufus'] = (
    population_data['Nufus']
    .astype(str)
    .str.replace(r'\D', '', regex=True)  # Remove non-numeric characters
    .astype(float)  # Convert to numeric
)

# Merge population and femicide data. A left join keeps province-years without any record (count = 0).
merged_data = pd.merge(
    population_data, femicide_data,
    on=['City', 'Year'],
    how='left'
)
merged_data['Femicide Count'] = merged_data['Femicide Count'].fillna(0)
merged_data = merged_data[merged_data['City'] != 'Toplam-Total']  # Drop the national total row.

# Records per 100,000 inhabitants per year over the whole period:
# total records divided by the sum of the yearly populations.
totals = merged_data.groupby('City')[['Femicide Count', 'Nufus']].sum().reset_index()
totals['Mean Femicide Rate'] = totals['Femicide Count'] / totals['Nufus'] * 100000
mean_femicide_rates = totals[['City', 'Mean Femicide Rate']]

try:
    mean_femicide_rates_path = pd.DataFrame(mean_femicide_rates)
    mean_femicide_rates_path.to_csv('mean_femicide_rates_by_city_between_2008_2023.csv', index = False)
    print('Successfully converted mean_femicide_rates_by_city_between_2008_2023 to .csv')
except Exception as e:
    print(f"Error converting mean_femicide_rates_by_city_between_2008_2023 to .csv: {e}")
    sys.exit(1)

# Display results
# print(mean_femicide_rates)
# ------------------------------- Geopmapping of Mean Femicide Rates in Turkey (2008-2023) --------------------

# Load the GeoJSON file for Turkey map
geojson_path = "tr-cities-utf8.json"
turkey_map = gpd.read_file(geojson_path)

# Normalize city names in the GeoJSON for consistent merging
turkey_map['City'] = turkey_map['name'].str.strip().str.title()

# Merge the map data with mean femicide rates
map_data = turkey_map.merge(mean_femicide_rates, left_on='City', right_on='City', how='left')

# Fill missing values for visualization
map_data['Mean Femicide Rate'] = map_data['Mean Femicide Rate'].fillna(0)

# Set up a color palette using seaborn
cmap = sns.color_palette("Reds", as_cmap=True)

# Plot the map
fig, ax = plt.subplots(figsize=(15, 10))
map_data.plot(
    column='Mean Femicide Rate',
    cmap=cmap,
    linewidth=0.8,
    edgecolor='black',
    legend=True,
    legend_kwds={
        'label': "Records per 100,000 inhabitants per year (2008-2023)",
        'orientation': "vertical"
    },
    ax=ax
)

# Customize the plot
ax.set_title("Femicide Records per 100,000 Inhabitants in Turkey (2008-2023)", fontsize=16, weight='bold')
ax.set_axis_off()
plt.tight_layout()

# Save the map as a PNG file
output_map_path = "mean_femicide_rate_map_turkey.png"
plt.savefig(output_map_path, dpi=300)
plt.show()
# --------------------------------------------------------------------------------------------------------
