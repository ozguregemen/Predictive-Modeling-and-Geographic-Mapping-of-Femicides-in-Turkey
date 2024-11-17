import geopandas as gpd
import pandas as pd
import matplotlib as plt
import csv

# Paths to your files
#shapefile_path = r"C:\Users\ozgur\Desktop\kadın-cinayetlerine-yonelik-universite-tezi\turkey-shapefile"  # Update this
#csv_path = r"C:\Users\ozgur\Desktop\kadın-cinayetlerine-yonelik-universite-tezi\anitsayaci.csv"  # Update this if different

# Load shapefile
try:
    # turkey_map = gpd.read_file(shapefile_path)
    turkey_map = gpd.read_file(r'TUR_adm/TUR_adm1.shp', encoding='utf-8')
    print("Shapefile loaded successfully!")
    print("Shapefile columns:", turkey_map.columns)
except Exception as e:
    print(f"Error loading shapefile: {e}")

# Load and clean CSV data
try:
    femicide_data = pd.read_csv("anitsayaci.csv", encoding='utf-8')
    print("CSV file loaded successfully!")

  # Directly inspect the columns
    print("CSV columns:", femicide_data.columns)

    # Clean and standardize city names
    if 'City' in femicide_data.columns:
        femicide_data['City'] = femicide_data['City'].str.strip().str.lower()
        # Aggregate femicide counts by city
        city_femicide_counts = femicide_data['City'].value_counts().reset_index()
        city_femicide_counts.columns = ['city', 'femicide_rate']
        print(city_femicide_counts.head())
    else:
        print("Error: Column 'City' not found in CSV.")
except Exception as e:
    print(f"Error loading or cleaning CSV file: {e}")

# Merge shapefile with CSV data
try:
    # Replace 'city_column_in_shapefile' with the actual city column name in your new shapefile
    city_column_in_shapefile = 'city_name'  # Update based on your shapefile
    if city_column_in_shapefile not in turkey_map.columns:
        print(f"Error: Column '{city_column_in_shapefile}' not found in shapefile.")
    else:
        turkey_map[city_column_in_shapefile] = turkey_map[city_column_in_shapefile].str.lower()
        turkey_map = turkey_map.merge(city_femicide_counts, left_on=city_column_in_shapefile, right_on='city', how='left')
        print("Data merged successfully!")
except Exception as e:
    print(f"Error merging data: {e}")

# Plot map
try:
    if 'femicide_rate' in turkey_map.columns:
        turkey_map.plot(
            column='femicide_rate',  # Column to color-code
            cmap='Reds',            # Color map
            legend=True,            # Show legend
            edgecolor='black',      # Add borderlines
            missing_kwds={"color": "lightgrey", "label": "No data"}  # Handle missing data
        )
        import matplotlib.pyplot as plt
        plt.title("Femicide Rates in Turkey (2008-2024)")
        plt.axis('off')
        plt.show()
    else:
        print("Error: 'femicide_rate' column not found in merged data.")
except Exception as e:
    print(f"Error during plotting: {e}")