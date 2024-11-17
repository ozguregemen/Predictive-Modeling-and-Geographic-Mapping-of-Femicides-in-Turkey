import geopandas as gpd
import pandas as pd
import matplotlib as plt
import csv

# # Paths to your files
# shapefile_path = r"C:\Users\ozgur\Desktop\kadın-cinayetlerine-yonelik-universite-tezi\turkey-shapefile"  # Update this
# #csv_path = r"C:\Users\ozgur\Desktop\kadın-cinayetlerine-yonelik-universite-tezi\anitsayaci.csv"  # Update this if different

# # Load shapefile
# try:
#     turkey_map = gpd.read_file(shapefile_path)
#     print("Shapefile loaded successfully!")
# except Exception as e:
#     print(f"Error loading shapefile: {e}")

# # Load and clean CSV data
# try:
#     femicide_data = pd.read_csv("anitsayaci.csv", encoding='utf-8')
#     print("CSV file loaded successfully!")

#  # Clean column names
#     femicide_data.columns = [col.strip().lower().replace(" ", "_") for col in femicide_data.columns]
#     print("Cleaned CSV columns:", femicide_data.columns)

#     # Extract and clean city names
#     if 'city' in femicide_data.columns:
#         femicide_data['city'] = femicide_data['city'].str.strip().str.lower()
#         # Aggregate femicide counts by city
#         city_femicide_counts = femicide_data['city'].value_counts().reset_index()
#         city_femicide_counts.columns = ['city', 'femicide_rate']
#         print(city_femicide_counts.head())
#     else:
#         print("Error: Column 'City' not found in CSV.")
# except Exception as e:
#     print(f"Error loading or cleaning CSV file: {e}")

# # Merge shapefile with CSV data
# try:
#     # Check for the correct city name column in shapefile
#     turkey_map.columns = [col.lower() for col in turkey_map.columns]
#     print("Available columns in shapefile:", turkey_map.columns)

#     # Replace 'correct_column_name_here' with the actual city column name in your shapefile
#     city_column_in_shapefile = 'correct_column_name_here'  # Update with actual name
#     if city_column_in_shapefile not in turkey_map.columns:
#         print(f"Error: Column '{city_column_in_shapefile}' not found in shapefile.")
#     else:
#         turkey_map = turkey_map.merge(city_femicide_counts, left_on=city_column_in_shapefile, right_on='city', how='left')
#         print("Data merged successfully!")
# except Exception as e:
#     print(f"Error merging data: {e}")

# # Plot map
# try:
#     if 'femicide_rate' in turkey_map.columns:
#         turkey_map.plot(
#             column='femicide_rate',  # Column to color-code
#             cmap='Reds',            # Color map
#             legend=True,            # Show legend
#             edgecolor='black',      # Add borderlines
#             missing_kwds={"color": "lightgrey", "label": "No data"}  # Handle missing data
#         )
#         import matplotlib.pyplot as plt
#         plt.title("Femicide Rates in Turkey (2008-2024)")
#         plt.axis('off')
#         plt.show()
#     else:
#         print("Error: 'femicide_rate' column not found in merged data.")
# except Exception as e:
#     print(f"Error during plotting: {e}")
countries = gpd.read_file("countries.geojson")
countries.plot()
countries[countries["ADMIN"]=="Turkey"].plot()
# turkey_geo = gpd.read_file(r'TUR_adm/TUR_adm1.shp')
# turkey = turkey_geo[["NAME_1","geometry"]]
# turkey.rename(columns={"NAME_1":"Province"},inplace=True)
# turkey.plot(figsize=(15,15),edgecolor="k",facecolor="none")