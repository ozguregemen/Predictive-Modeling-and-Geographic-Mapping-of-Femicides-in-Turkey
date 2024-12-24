import json
import plotly.express as px
import pandas as pd

# Veriyi yükleyin
df = pd.read_csv(r'C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\merged_femicide_df.csv')

# Şehir bazında toplam cinayet sayılarını hesaplayın
city_counts = df['City'].value_counts().reset_index()
city_counts.columns = ['City', 'Femicide Count']

# Şehir koordinatlarını içeren JSON dosyasını yükleyin
json_path = r'C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\iller.json'
with open(json_path, 'r', encoding='utf-8') as file:
    city_data = json.load(file)

# Şehir isimleri ve koordinatlarını hazırlayın
city_coords = [
    {
        'City': entry['il_adi'],
        'lat': entry['lat'],
        'lon': entry['lon']
    }
    for entry in city_data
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
