import pandas as pd
import plotly.express as px
import json

# Kadın cinayeti verisini yükleyin
df = pd.read_csv(r'C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\merged_femicide_df.csv')

# Şehir bazında toplam cinayet sayısını hesaplayın
city_counts = df['City'].value_counts().reset_index()
city_counts.columns = ['City', 'Femicide Count']

# GeoJSON dosyasını yükleyin
with open(r'C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\iller.json', 'r', encoding='utf-8') as file:
    turkey_geojson = json.load(file)

# İnteraktif haritayı oluşturun
fig = px.choropleth(
    city_counts,
    geojson=turkey_geojson,
    locations='City',  # Veri çerçevesindeki şehir isimleri
    featureidkey='properties.name',  # GeoJSON'daki şehir isimleri
    color='Femicide Count',  # Haritada gösterilecek değer
    color_continuous_scale='Reds',  # Renk skalası
    title='Türkiye Kadın Cinayeti Haritası'
)

# Harita ölçeklendirme ve görünüm ayarları
fig.update_geos(
    fitbounds="locations",  # Haritayı verilere uygun şekilde ölçeklendir
    visible=False  # Arka plan haritasını gizle
)

# Haritayı göster
fig.show()
