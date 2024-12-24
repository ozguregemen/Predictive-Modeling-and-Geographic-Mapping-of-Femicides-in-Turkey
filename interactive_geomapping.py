import json
import pandas as pd
import plotly.express as px

# Adım 1: Veriyi yükleyin
df = pd.read_csv(r'C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\merged_femicide_df.csv')

# Şehir bazında toplam cinayet sayılarını hesaplayın
city_counts = df['City'].value_counts().reset_index()
city_counts.columns = ['City', 'Femicide Count']

# GeoJSON dosyasını yükleyin
geojson_path = r'C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\tr-cities-utf8.json'
with open(geojson_path, 'r', encoding='utf-8') as file:
    turkey_geojson = json.load(file)

# Haritayı oluşturun
fig = px.choropleth(
    city_counts,
    geojson=turkey_geojson,
    locations='City',
    featureidkey='properties.name',
    color='Femicide Count',
    color_continuous_scale='Reds',
    title='Türkiye Femicide Map (2008-2024)'
)

# Hover özelliğini iyileştirin
fig.update_traces(
    marker_line_width=2,  # Sınır çizgisi genişliği arttırıldı
    marker_line_color='black',  # Sınır çizgisi rengi siyah yapıldı
    hovertemplate="<b>%{location}</b><br>Femicide Count: %{z}<extra></extra>"
)

# Harita ayarlarını Türkiye ile sınırlayın
fig.update_geos(
    fitbounds="locations",  # Verilere göre haritayı ölçekle
    visible=False  # Harita tabanını gizle
)

# Başlığı ortala ve daha aşağı çek, büyüt
fig.update_layout(
    title={
        'text': 'Türkiye Femicide Map (2008-2024)',
        'x': 0.5,
        'y': 0.9,  # Daha aşağı konumlandırıldı
        'font': {'size': 24}  # Yazı boyutu büyütüldü
    }
)

# Haritayı göster
fig.show()
