import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import plotly as py
import seaborn as sns
from plotly.offline import init_notebook_mode, iplot
import plotly.graph_objects as go
import plotly.express as px
import plotly.io as pio

# Configure Plotly to render visualizations in the browser.
pio.renderers.default = 'browser'

# Load the dataset into a pandas DataFrame
femicide_data = pd.read_excel(r'C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\merged_translated_femicide_df.xlsx')
# Print dataset information for a quick overview
print(femicide_data.info())

# Preprocessing date-related fields
# Convert the 'Date' column to a datetime object
femicide_data['Date'] = pd.to_datetime(femicide_data['Date'], format='%d/%m/%Y', errors='coerce')
# Extract the year from the 'Date' column and create a new 'Year' column
femicide_data['Year'] = femicide_data['Date'].dt.year

# Filter for data related to specific cities
# Only include data from the top 10 most populated cities in Turkey
cities = femicide_data.loc[
    femicide_data['City'].isin([
        'İstanbul', 'Ankara', 'İzmir', 'Bursa', 'Antalya', 'Konya', 'Adana', 'Şanlıurfa', 'Gaziantep', 'Kocaeli'
    ])
].copy()

# Set the city column as a categorical type for ordered visualization
city_order = [
    'İstanbul', 'Ankara', 'İzmir', 'Bursa', 'Antalya', 'Konya', 'Adana', 'Şanlıurfa', 'Gaziantep', 'Kocaeli'
]
cities['City'] = pd.Categorical(cities['City'], categories=city_order, ordered=True)

# Create a scatter plot with Plotly Express
fig = px.scatter(
    data_frame=cities,
    x='Year',                               # Horizontal axis represents the year of the incident
    y='City',                               # Vertical axis represents the cities
    color='Method of killing',              # Use color to differentiate killing methods
    category_orders={"City": city_order},   # Ensure cities appear in the specified order
    labels={"x": "Year", "y": "City", "color": "Method of Killing"}
)

# Create a scatter plot with Plotly Express
description = "Methods of the Killings in Top 10 Big Cities in Turkey"
fig.update_layout(
    xaxis_title="Year",     # Title for the x-axis
    yaxis_title="Cities",   # Title for the y-axis
    title=description       # Add a title describing the visualization
)

# Render the visualization in the browser
fig.show()

# Save the figure as a PNG file
output_path = 'top_10_city_method_of_killing.png'
fig.write_image(output_path, format='png', scale=2)
print(f"Plot saved as PNG at {output_path}")