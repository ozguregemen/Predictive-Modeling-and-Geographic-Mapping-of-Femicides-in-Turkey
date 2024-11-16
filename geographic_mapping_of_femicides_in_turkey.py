import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt

# Load Turkey shapefile
turkey_map = gpd.read_file("path_to_turkey_shapefile.shp")

# Load your femicide data
femicide_data = pd.read_csv("femicide_rates.csv")

# Standardize city names to lowercase for consistency
turkey_map['city_name'] = turkey_map['city_name'].str.lower()
femicide_data['city'] = femicide_data['city'].str.lower()

# Merge femicide data with shapefile
turkey_map = turkey_map.merge(femicide_data, left_on='city_name', right_on='city', how='left')

# Plot the data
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
