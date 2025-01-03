from dash import Dash, dcc, html, Input, Output
import json
import pandas as pd
import plotly.express as px

# Veri setini yükleyin
femicide_data = pd.read_excel(r'C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\merged_translated_femicide_df.xlsx')

# Şehir bazında toplam cinayet sayılarını hesaplayın ve detayları ekleyin
femicide_data['Date'] = pd.to_datetime(femicide_data['Date'], format='%d/%m/%Y', errors='coerce')
femicide_data['Year'] = femicide_data['Date'].dt.year
femicide_data['Full_Name'] = femicide_data['Name'] + ' ' + femicide_data['Surname']

city_counts = femicide_data.groupby('City').agg(
    Victim_List=('Full_Name', list),  # Ölen kadınların tam isimlerini listele
    Cause_List=('Reason', list),      # Öldürülme şekillerini listele
    Date_List=('Date', list),         # Cinayet tarihlerini listele
    Femicide_Count=('Full_Name', 'count')  # Öldürülen kişi sayısı
).reset_index()

# ---------------------------------------- Age Class Distribution ----------------------------------------------
# Veriyi işlemek
# Yaş sütununu temizle ve sayısal değerlere dönüştür
def preprocess_age_column(age_column):
    # Reşit/Reşit değil gibi değerleri NaN yap
    age_column = age_column.replace(['Reşit', 'Reşit değil', 'Reşit Değil', 'Unknown'], None)
    # Sayısal değerlere dönüştür
    return pd.to_numeric(age_column, errors='coerce')

# Yaş sütununu işleme
femicide_data['Age'] = preprocess_age_column(femicide_data['Age'])

# Yaş aralıklarını gruplandır
def group_ages(age_series):
    bins = [-1, 17, 25, 35, 45, 55, float('inf')]
    labels = ['Minor (<18)', 'Young Adult (18-25)', 'Early Middle Age (26-35)',
              'Middle Age (36-45)', 'Late Middle Age (46-55)', 'Senior (56+)']
    categorized = pd.cut(age_series, bins=bins, labels=labels, right=False)
    return categorized

# Yaş grupları ve kategoriler
age_ranges = group_ages(femicide_data['Age'])
age_range_counts = age_ranges.value_counts()

# Minor/Adult kategorileri
def classify_minor_adult(age):
    if age < 18:
        return 'Minor'
    elif age >= 18:
        return 'Adult'
    else:
        return 'Unknown'

femicide_data['Age Class'] = femicide_data['Age'].apply(classify_minor_adult)
age_class_counts = femicide_data['Age Class'].value_counts()

# Minor ve Adult kategorilerini filtrele (Unknown olanları çıkar)
filtered_age_classes = femicide_data[femicide_data['Age Class'].isin(['Minor', 'Adult'])]
filtered_age_class_counts = filtered_age_classes['Age Class'].value_counts()

# Categorized Age Distribution grafiği
fig_categorized_ages = px.pie(
    values=age_range_counts.values,
    names=age_range_counts.index,
    title="Categorized Age Distribution",
    hole=0.4
)

fig_categorized_ages.update_layout(
    title={
        'text': "Categorized Age Distribution",
        'x': 0.5,
        'xanchor': 'center',
        'font': {
            'family': 'Lato, sans-serif',
            'size': 18
        }
    }
)

fig_categorized_ages.update_traces(
    textposition="inside",
    hovertemplate='%{label}<br>%{value} Women'
)


# Minor/Adult Age Class Distribution grafiği
fig_age_classes = px.pie(
    values=filtered_age_class_counts.values,
    names=filtered_age_class_counts.index,
    title="Age Class Distribution (Minor/Adult)",
    hole=0.4
)

fig_age_classes.update_layout(
    title={
        'text': "Age Class Distribution (Minor/Adult)",
        'x': 0.5,
        'xanchor': 'center',
        'font': {
            'family': 'Lato, sans-serif',
            'size': 18
        }
    }
)

fig_age_classes.update_traces(
    textposition="inside",
    hovertemplate='%{label}<br>%{value} Women',
    marker=dict(colors=["#636EFA", "#EF553B"])  # Örnek renk düzenlemesi
)


# --------------------------------------------------------------------------------------------------------------

# GeoJSON dosyasını yükleyin
geojson_path = r'C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\tr-cities-utf8.json'
with open(geojson_path, 'r', encoding='utf-8') as file:
    turkey_geojson = json.load(file)


# Dash uygulaması oluştur
app = Dash(
    __name__,
    external_stylesheets=['assets/style.css']
)

# Haritayı oluşturun
map_fig = px.choropleth(
    city_counts,
    geojson=turkey_geojson,
    locations='City',
    featureidkey='properties.name',
    color='Femicide_Count',
    color_continuous_scale='Reds',
    custom_data=['Femicide_Count', 'Victim_List', 'Cause_List', 'Date_List']
)

# Hover özelliğini iyileştirin
map_fig.update_traces(
    marker_line_width=2,
    marker_line_color='black',
    hovertemplate=(
        "<b>%{location}</b><br>"
        "Femicide Count: %{customdata[0]}<br>"
        "Click for more details<extra></extra>"
    )
)

# Harita ayarlarını Türkiye ile sınırlayın
map_fig.update_geos(
    fitbounds="locations",
    visible=False
)

# Scatter plot oluşturun
city_order = [
    'İstanbul', 'Ankara', 'İzmir', 'Bursa', 'Antalya', 'Konya', 'Adana', 'Şanlıurfa', 'Gaziantep', 'Kocaeli'
]
cities = femicide_data.loc[
    femicide_data['City'].isin(city_order)
].copy()
cities['City'] = pd.Categorical(cities['City'], categories=city_order, ordered=True)

scatter_fig = px.scatter(
    data_frame=cities,
    x='Year',
    y='City',
    color='Method of killing',
    category_orders={"City": city_order},
    labels={"x": "Year", "y": "City", "color": "Method of Killing"}
)

scatter_fig.update_layout(
    xaxis_title="Year",
    yaxis_title="Cities",
    title={
        'text': "Methods of the Killings in Top 10 Big Cities in Turkey",
        'x': 0.5,
        'xanchor': 'center',
        'font': {
            'family': 'Lato, sans-serif',
            'size': 18,
            'weight' : 'bold'
        }
    },
    xaxis={
        'title': {
            'text': "Year",
            'font': {
                'family': 'Lato, sans-serif',
                'size': 14
            }
        }
    },
    yaxis={
        'title': {
            'text': "Cities",
            'font': {
                'family': 'Lato, sans-serif',
                'size': 14
            }
        }
    }
)


# Pie chart'ı başlatırken tüm verilerle başlatın
pie_chart = {
    'data': [{
        "labels": femicide_data['Method of killing'],
        "domain": {"x": [0, 1]},
        "name": "Methods of the Killings",
        "hoverinfo": "label+percent",
        "hole": .3,
        "type": "pie",
        "textinfo": "percent",
        "textfont": {
            "size": 14,
            "family": "Lato, sans-serif"  # Font ailesi eklendi
        },
        "textposition": "inside"
    }],
    "layout": {
        "title": {
            "text": "Methods of the Killings in 2008-2024",
            "x": 0.5,  # Ortalı yapmak için
            "xanchor": "center",
            "yanchor": "top",
            "font": {
                "size": 24,
                "family": "Lato, sans-serif",  # Font ailesi eklendi
                "color": "black",
                "weight": "bold"
            }
        },
        "legend": {
            "title": {
                "text": "Method of the Killing",
                "font": {
                    "size": 16,
                    "family": "Lato, sans-serif"  # Font ailesi eklendi
                }
            },
            "x": 1,
            "y": 0.5
        },
        "annotations": [
            {
                "font": {
                    "size": 20,
                    "family": "Lato, sans-serif"  # Font ailesi eklendi
                },
                "showarrow": False,
                "text": "",
                "x": 0.5,
                "y": 0.5
            }
        ]
    }
}


# Yeni bir dropdown bileşeni ekleyelim ve arayüz layoutuna dahil edelim.
year_selector = dcc.Dropdown(
    id='year_selector',
    options=[
        {'label': str(year), 'value': year} for year in sorted(femicide_data['Year'].unique())
    ],
    value=None,
    placeholder='Select a Year',
    clearable=True,
    persistence=True,
    persistence_type='session',
    style={
        'margin': '0',  # Fazladan boşlukları kaldır
        'width': '200px',  # Genişlik
        'textAlign': 'center',  # Metni ortala
        'fontFamily': 'Lato, sans-serif'
    },
)

# Dash uygulaması için layout
app.layout = html.Div([
    html.H1('Türkiye Femicide Map and Analysis', style={'textAlign': 'center', 'marginBottom': '20px', 'fontFamily': 'Lato, sans-serif'}),

    # Yıl Seçici
    html.Div([
        year_selector
    ], style={
        'position': 'absolute',  # Sağ üst köşeye sabitlemek için
        'top': '10px',  # Üstten boşluk
        'right': '10px',  # Sağdan boşluk
        'zIndex': 1000  # Diğer içeriklerin üstünde görünmesi için
    }),

    # Tek Çerçeve İçerisinde Detay ve Harita
    html.Div([
        # Detay Panosu
        html.Div([
            dcc.Markdown(id='details', style={
                'padding': '20px',
                'borderRight': '1px solid #ddd',  # Harita ile ayırıcı çizgi
                'fontFamily': 'Lato, sans-serif',
                'fontSize': '16px',
                'lineHeight': '1.5',
                'height': '100%',  # Çerçeveye uyumlu
                'overflowY': 'auto',
                'backgroundColor': '#f9f9f9',
                'margin': '0',  # Ekstra boşlukları kaldır
                'boxSizing': 'border-box',  # Padding ve border'ı hesaba kat
                'textAlign': 'center'  # Yazıları ortalamak
            })
        ], style={'flex': '1.5', 'height': '80vh', 'overflow': 'hidden'}),  # Genişliği artırıldı

        # Harita
        html.Div([
            dcc.Graph(id='map', figure=map_fig, style={
                'height': '100%',  # Tam yükseklik
                'width': '100%',  # Tam genişlik
                'margin': '0',  # Ekstra boşlukları kaldır
                'boxSizing': 'border-box'  # Padding ve border'ı hesaba kat
            })
        ], style={'flex': '3.3', 'height': '80vh', 'overflow': 'hidden'})
    ], style={
        'display': 'flex',
        'border': '1px solid #ddd',  # Ortak çerçeve sınırı
        'borderRadius': '5px',
        'boxShadow': '0px 4px 12px rgba(0, 0, 0, 0.1)',
        'overflow': 'hidden',
        'margin': '0 auto 40px auto',  # Alt kısma boşluk eklendi
        'width': '90%'  # Çerçeve genişliği
    }),

    # Alt Görseller (Scatter ve Pie Chart)
    html.Div([
        dcc.Graph(id='scatter', figure=scatter_fig, style={
            'height': '60vh',
            'marginBottom': '20px',
            'border': '1px solid #ddd',
            'boxShadow': '0px 4px 12px rgba(0, 0, 0, 0.1)',
            'borderRadius': '5px'
        }),

        dcc.Graph(
            id='pie_chart',
            figure=pie_chart,
            style={
                'height': '60vh',
                'marginBottom': '20px',
                'border': '1px solid #ddd',
                'boxShadow': '0px 4px 12px rgba(0, 0, 0, 0.1)',
                'borderRadius': '5px'
            }
        )
    ], style={'margin': '0 auto', 'width': '90%'}),

    # Yeni Bölüm: Yaş Dağılımı
    # Yaş Dağılımı Paneli
    html.Div([
        html.H2(id='age_distribution_title', style={
            'textAlign': 'center',
            'marginBottom': '20px',
            'fontFamily': 'Lato, sans-serif',
            'fontSize': '24px',
            'fontWeight': 'bold',
        }),
        html.Div([
            dcc.Graph(id='fig_categorized_ages', style={
                'flex': '1',
                'padding': '10px',
                # 'margin': '0'
            }),
            dcc.Graph(id='fig_age_classes', style={
                'flex': '1',
                'padding': '10px',
                # 'margin': '0'
            }),
        ], style={
            'display': 'flex',
            'justifyContent': 'space-between',
            'alignItems': 'center',
            # 'width': '100%'  # Grafiklerin genişliği eşitlendi
        }),
    ], style={
        'margin': '0 auto',  # Ortalamayı sağlamak için
        'marginLeft': '5%',  # Sol boşluğu artırarak hizalama
        'marginRight': '6.5%',  # Sağ boşluğu artırarak hizalama
        'width': '88.5%',  # Diğer panellerle uyumlu genişlik
        'border': '1px solid #ddd',
        'borderRadius': '5px',
        'padding': '10px',
        'boxShadow': '0px 4px 12px rgba(0, 0, 0, 0.1)',
    })
])

# Detaylar için callback
def format_details(victim_list, cause_list, date_list):
    details = "**Details**\n\n"
    details += "Victim          | Cause            | Date\n"
    details += "--------------- | ---------------- | ----------\n"
    for victim, cause, date in zip(victim_list, cause_list, date_list):
        formatted_date = date.strftime('%d/%m/%Y') if pd.notnull(date) else 'Unknown'
        details += f"{victim:<15} | {cause:<16} | {formatted_date}\n"
    return details

@app.callback(
    Output('details', 'children'),
    [Input('map', 'clickData'),
     Input('year_selector', 'value')]
)
def display_details(click_data, selected_year):
    if click_data is None:
        return "**Select a city to see details.**"

    city = click_data['points'][0]['location']

    # Seçilen yıl için filtreleme yap
    if selected_year:
        selected_data = femicide_data[(femicide_data['City'] == city) & (femicide_data['Year'] == selected_year)]
    else:
        selected_data = femicide_data[femicide_data['City'] == city]

    if selected_data.empty:
        return f"**No data available for {city} in {selected_year if selected_year else 'all years'}.**"

    # Detayları oluştur
    details = f"**City: {city}**\n\n**Details**\n\n"
    details += "Victim          | Cause            | Date\n"
    details += "--------------- | ---------------- | ----------\n"
    for _, row in selected_data.iterrows():
        formatted_date = row['Date'].strftime('%d/%m/%Y') if pd.notnull(row['Date']) else 'Unknown'
        details += f"{row['Full_Name']:<15} | {row['Reason']:<16} | {formatted_date}\n"
    
    return details

@app.callback(
    Output('map', 'figure'),
    Input('year_selector', 'value')
)
def update_map(selected_year):
    # Eğer yıl seçilmemişse tüm veriyi göster
    if not selected_year:
        filtered_data = city_counts
    else:
        # Seçilen yıla göre veriyi filtrele
        filtered_data = femicide_data[femicide_data['Year'] == selected_year].groupby('City').agg(
            Victim_List=('Full_Name', list),
            Cause_List=('Reason', list),
            Date_List=('Date', list),
            Femicide_Count=('Full_Name', 'count')
        ).reset_index()

        # Eksik şehirleri tamamlama
        all_cities = pd.DataFrame({'City': city_counts['City']})  # Tüm şehirleri al
        filtered_data = pd.merge(all_cities, filtered_data, on='City', how='left')  # Şehirleri birleştir
        filtered_data['Femicide_Count'] = filtered_data['Femicide_Count'].fillna(0)  # Eksik değerleri 0 ile doldur
        filtered_data['Victim_List'] = filtered_data['Victim_List'].fillna('').apply(list)
        filtered_data['Cause_List'] = filtered_data['Cause_List'].fillna('').apply(list)
        filtered_data['Date_List'] = filtered_data['Date_List'].fillna('').apply(list)

    # Haritayı yeniden oluştur
    updated_map_fig = px.choropleth(
        filtered_data,
        geojson=turkey_geojson,
        locations='City',
        featureidkey='properties.name',
        color='Femicide_Count',
        color_continuous_scale='Reds',
        custom_data=['Femicide_Count', 'Victim_List', 'Cause_List', 'Date_List']
    )

    # Harita düzenlemelerini güncelle
    updated_map_fig.update_traces(
        marker_line_width=2,
        marker_line_color='black',
        hovertemplate=(
            "<b>%{location}</b><br>"
            "Femicide Count: %{customdata[0]}<br>"
            "Click for more details<extra></extra>"
        )
    )

    updated_map_fig.update_geos(
        fitbounds="locations",
        visible=False
    )

    return updated_map_fig

@app.callback(
    Output('pie_chart', 'figure'),
    Input('year_selector', 'value')  # Yıl seçiciye bağlı olarak güncellenecek
)
def update_pie_chart(selected_year):
    # Seçilen yıla göre veriyi filtrele
    if selected_year:
        femicide_data_filtered = femicide_data[femicide_data['Year'] == selected_year]
    else:
        femicide_data_filtered = femicide_data

    # Verileri gruplandır ve say
    method_counts = femicide_data_filtered['Method of killing'].value_counts()

    # Yüzde hesaplamak için toplam sayıyı al
    total_count = method_counts.sum()

    # Hover bilgisi için "%52.8 Firearm, 205 Women" formatında metinler oluştur
    hover_texts = [
        f"{(count / total_count * 100):.1f}% {method}<br>{count} Women"
        for method, count in zip(method_counts.index, method_counts.values)
    ]

    # Pie chart için veri hazırla
    pie_chart = {
        'data': [dict(
            labels=method_counts.index,
            values=method_counts.values,
            type='pie',
            hole=0.3,
            textinfo='label+percent',
            textposition='inside',
            hoverinfo='text',
            text=hover_texts  # Özel hover metni burada kullanılıyor
        )],
        'layout': dict(
            title={
                'text': f"Methods of the Killings in {selected_year if selected_year else '2008-2024'}",
                'x': 0.5,
                'xanchor': 'center',
                'font': {
                    'size': 24,  # Başlık yazı boyutu
                    'family': 'Lato, sans-serif',  # Font ailesi
                    'weight': 'bold'  # Yazı kalınlığı
                }
            },
            legend=dict(
                title={
                    'text': "Method of Killing",
                    'font': {
                        'size': 16,  # Legend başlık yazı boyutu
                        'family': 'Lato, sans-serif',  # Font ailesi
                        'weight': 'normal'  # Yazı kalınlığı
                    }
                },
                x=1,
                y=0.5
            )
        )

    }

    return pie_chart

@app.callback(
    [Output('fig_categorized_ages', 'figure'),
     Output('fig_age_classes', 'figure'),
     Output('age_distribution_title', 'children')],  # Yeni Output eklendi
    [Input('year_selector', 'value')]
)
def update_age_distribution(selected_year):
    if selected_year:
        # Seçilen yıla göre veri süzme
        filtered_data = femicide_data[femicide_data['Year'] == selected_year]
        title_text = f"Femicide Age Class Distribution in {selected_year}"
    else:
        # Tüm yılları kullan
        filtered_data = femicide_data
        title_text = "Femicide Age Class Distribution in 2008-2024"

    # Yaş aralıkları için güncellenmiş veri
    age_ranges = group_ages(filtered_data['Age'])
    age_range_counts = age_ranges.value_counts()

    # Minor/Adult kategorileri için güncellenmiş veri
    filtered_age_classes = filtered_data[filtered_data['Age Class'].isin(['Minor', 'Adult'])]
    age_class_counts = filtered_age_classes['Age Class'].value_counts()

    # Güncellenmiş grafikleri oluşturma
    fig_categorized_ages = px.pie(
        values=age_range_counts.values,
        names=age_range_counts.index,
        title="Categorized Age Distribution",
        hole=0.4
    )
    fig_categorized_ages.update_traces(textposition="inside", hovertemplate='%{label}<br>%{value} Women')

    fig_age_classes = px.pie(
        values=age_class_counts.values,
        names=age_class_counts.index,
        title="Age Class Distribution (Minor/Adult)",
        hole=0.4
    )
    fig_age_classes.update_traces(textposition="inside", hovertemplate='%{label}<br>%{value} Women')

    return fig_categorized_ages, fig_age_classes, title_text  # Yeni başlık döndürülüyor


if __name__ == '__main__':
    app.run_server(debug=True)
