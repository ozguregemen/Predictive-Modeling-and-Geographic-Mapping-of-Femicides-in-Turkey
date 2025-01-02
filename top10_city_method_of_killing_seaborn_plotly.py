import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import plotly as py
import seaborn as sns
from plotly.offline import init_notebook_mode, iplot
import plotly.graph_objects as go
import plotly.express as px
import plotly.io as pio

# Plotly'nin görselleştirmeyi tarayıcıda açması için ayar
pio.renderers.default = 'browser'

# Veri setini yükleme
femicide_data = pd.read_excel(r'C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\merged_translated_femicide_df.xlsx')
print(femicide_data.info())

# Tarih verilerini düzenleme
femicide_data['Date'] = pd.to_datetime(femicide_data['Date'], format='%d/%m/%Y', errors='coerce')
femicide_data['Year'] = femicide_data['Date'].dt.year

# İlgili şehirleri filtreleme
cities = femicide_data.loc[
    femicide_data['City'].isin([
        'İstanbul', 'Ankara', 'İzmir', 'Bursa', 'Antalya', 'Konya', 'Adana', 'Şanlıurfa', 'Gaziantep', 'Kocaeli'
    ])
].copy()

# Şehirlerin sıralı görünmesi için kategori olarak ayarlama
city_order = [
    'İstanbul', 'Ankara', 'İzmir', 'Bursa', 'Antalya', 'Konya', 'Adana', 'Şanlıurfa', 'Gaziantep', 'Kocaeli'
]
cities['City'] = pd.Categorical(cities['City'], categories=city_order, ordered=True)

# Görselleştirme
fig = px.scatter(
    data_frame=cities,
    x='Year',
    y='City',
    color='Method of killing',
    category_orders={"City": city_order},
    labels={"x": "Year", "y": "City", "color": "Method of Killing"}
)

# Layout ayarları
description = "Methods of the Killings in Top 10 Big Cities in Turkey"
fig.update_layout(
    xaxis_title="Year",
    yaxis_title="Cities",
    title=description
)

# Grafik gösterimi
fig.show()
