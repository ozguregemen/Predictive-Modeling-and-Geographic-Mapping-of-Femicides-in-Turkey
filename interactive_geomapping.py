import json
import plotly.express as px
import pandas as pd

# Veriyi yükleyin
df = pd.read_csv(r'C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\merged_femicide_df.csv')

# Şehir bazında toplam cinayet sayılarını hesaplayın
city_counts = df['City'].value_counts().reset_index()
city_counts.columns = ['City', 'Femicide Count']

# GeoJSON dosyasını yükleyin
geojson_path = r'C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\tr-cities-utf8.json'
with open(geojson_path, 'r', encoding='utf-8') as file:
    turkey_geojson = json.load(file)

# Şehir koordinatlarını hazırlayın
city_coords = [
    {
        'City': feature['properties']['name'],
        'lat': feature['properties']['latitude'],
        'lon': feature['properties']['longitude']
    }
    for feature in turkey_geojson['features']
]

coords_df = pd.DataFrame(city_coords)

# Cinayet verisi ile koordinatları birleştirin
merged_data = pd.merge(city_counts, coords_df, on='City')

# Haritayı oluşturun
fig = px.scatter_mapbox(
    merged_data,
    lat='lat',
    lon='lon',
    size='Femicide Count',
    hover_name='City',
    hover_data={'Femicide Count': True},
    color_discrete_sequence=['purple'],
    size_max=30,
    zoom=5,
    title='Türkiye Kadın Cinayeti Haritası'
)

# Harita ayarları
fig.update_layout(
    mapbox_style="carto-positron",
    margin={"r":0,"t":0,"l":0,"b":0},
    title_x=0.5
)

fig.show()
