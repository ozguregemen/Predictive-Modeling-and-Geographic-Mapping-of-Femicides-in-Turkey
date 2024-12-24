import json
import plotly.express as px
import pandas as pd

# Veriyi yükleyin
df = pd.read_csv(r'C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\merged_femicide_df.csv')

# Şehir bazında toplam cinayet sayılarını hesaplayın
city_counts = df['City'].value_counts().reset_index()
city_counts.columns = ['City', 'Femicide Count']

# GeoJSON dosyasını yükleyin
geojson_path =r'C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\tr-cities-utf8.json'
with open(geojson_path, 'r', encoding='utf-8') as file:
    turkey_geojson = json.load(file)

# Harita oluşturma
fig = px.choropleth(
    city_counts,
    geojson=turkey_geojson,
    locations='City',
    featureidkey='properties.name',
    color='Femicide Count',
    color_continuous_scale='Reds',
    title='Türkiye Kadın Cinayeti Haritası'
)

fig.update_geos(fitbounds="locations", visible=False)
fig.show()
