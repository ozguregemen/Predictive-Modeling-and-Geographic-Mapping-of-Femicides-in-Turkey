import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
import csv

# Paths to your files
shapefile_path = r"C:\Users\ozgur\Desktop\kadın-cinayetlerine-yonelik-universite-tezi\turkey-shapefile"  # Update this
#csv_path = r"C:\Users\ozgur\Desktop\kadın-cinayetlerine-yonelik-universite-tezi\anitsayaci.csv"  # Update this if different

# Load shapefile
try:
    turkey_map = gpd.read_file(shapefile_path)
    print("Shapefile loaded successfully!")
except Exception as e:
    print(f"Error loading shapefile: {e}")

# Load and clean CSV data
try:
    femicide_data = pd.read_csv("anitsayaci.csv")
    print("CSV file loaded successfully!")

    # Strip braces from the data
    for col in femicide_data.columns:
        femicide_data[col] = femicide_data[col].str.strip("{}").str.strip("'")
    
    # Extract city from 'city/district' column
    femicide_data['city'] = femicide_data['city/district'].str.split(",").str[0].str.lower()
    
    # Count femicide occurrences by city
    city_femicide_counts = femicide_data['city'].value_counts().reset_index()
    city_femicide_counts.columns = ['city', 'femicide_rate']
    print("Data cleaned and aggregated by city.")
except Exception as e:
    print(f"Error loading or cleaning CSV file: {e}")

# Merge shapefile with femicide data
try:
    turkey_map['city_name'] = turkey_map['city_name'].str.lower()  # Ensure consistency in names
    turkey_map = turkey_map.merge(city_femicide_counts, left_on='city_name', right_on='city', how='left')
    print("Shapefile merged with femicide data.")
except Exception as e:
    print(f"Error merging data: {e}")

# Plot the map
try:
    turkey_map.plot(
        column='femicide_rate',  # Column to color-code
        cmap='Reds',            # Color map
        legend=True,            # Show legend
        edgecolor='black',      # Add borderlines
        missing_kwds={"color": "lightgrey", "label": "No data"}  # Handle missing data
    )
    plt.title("Femicide Rates in Turkey (2008-2024)")
    plt.axis('off')  # Remove axes for a cleaner map
    plt.show()
except Exception as e:
    print(f"Error during plotting: {e}")

# Dosyayı yükleme kısmı başarılı. Dosyadan veriyi doğru çekme kısmı düzeltilecek. 
# Shapefile dosyası folder'a dahil edilecek ki global olsun. 
# Şimdilik dosyanın işe yarar olup olmadığını anlayana kadar local'den çalıştırıyorum. - Özgür 