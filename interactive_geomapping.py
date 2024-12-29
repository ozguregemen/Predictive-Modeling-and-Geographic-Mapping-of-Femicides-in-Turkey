import json
import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

# Veriyi yükleyin
df = pd.read_csv(r'C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\merged_femicide_df_fixed_turkish.csv')

# Şehir bazında toplam cinayet sayılarını hesaplayın ve detayları ekleyin
df['Full_Name'] = df['Name'] + ' ' + df['Surname']

city_counts = df.groupby('City').agg(
    Victim_List=('Full_Name', list),  # Ölen kadınların tam isimlerini listele
    Cause_List=('Reason', list),      # Öldürülme şekillerini listele
    Date_List=('Date', list),         # Cinayet tarihlerini listele
    Femicide_Count=('Full_Name', 'count')  # Öldürülen kişi sayısı
).reset_index()

# GeoJSON dosyasını yükleyin
geojson_path = r'C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\tr-cities-utf8.json'
with open(geojson_path, 'r', encoding='utf-8') as file:
    turkey_geojson = json.load(file)

# Dash uygulaması oluştur
app = Dash(__name__)

# Haritayı oluşturun
fig = px.choropleth(
    city_counts,
    geojson=turkey_geojson,
    locations='City',
    featureidkey='properties.name',
    color='Femicide_Count',
    color_continuous_scale='Reds',
    custom_data=['Femicide_Count', 'Victim_List', 'Cause_List', 'Date_List']
)

# Hover özelliğini iyileştirin
fig.update_traces(
    marker_line_width=2,
    marker_line_color='black',
    hovertemplate=(
        "<b>%{location}</b><br>"
        "Femicide Count: %{customdata[0]}<br>"
        "Click for more details<extra></extra>"
    )
)

# Harita ayarlarını Türkiye ile sınırlayın
fig.update_geos(
    fitbounds="locations",
    visible=False
)

# Dash uygulaması için layout
app.layout = html.Div([
    html.H1('Türkiye Femicide Map (2008-2024)', style={'textAlign': 'center'}),
    html.Div([
        dcc.Markdown(id='details', style={
            'flex': '1',
            'order': 1,  # Öncelikli sıraya koyar
            'padding': '20px',
            'border': '1px solid black',
            'margin': '10px',
            'fontSize': '16px',
            'lineHeight': '1.5',
            'maxHeight': '80vh',
            'overflowY': 'auto',
            'backgroundColor': '#f9f9f9'
        }),
        dcc.Graph(id='map', figure=fig, style={
            'flex': '3',
            'order': 2,  # İkinci sıraya koyar
            'height': '80vh'
        }),
    ], style={'display': 'flex'})
])

# def format_details(victim_list, cause_list, date_list):
#     details = "**Details**\n\n"
#     details += "| Victim       | Cause       | Date       |\n"
#     details += "|--------------|-------------|------------|\n"
#     for victim, cause, date in zip(victim_list, cause_list, date_list):
#         details += f"| {victim} | {cause} | {date} |\n"
#     return details

def format_details(victim_list, cause_list, date_list):
    # Başlıkları ve ayracı ekleyin
    details = "**Details**\n\n"
    details += "Victim          | Cause            | Date\n"
    details += "--------------- | ---------------- | ----------\n"

    # Her bir satırı ekleyin
    for victim, cause, date in zip(victim_list, cause_list, date_list):
        details += f"{victim:<15} | {cause:<16} | {date}\n"

    return details


@app.callback(
    Output('details', 'children'),
    Input('map', 'clickData')
)
def display_details(click_data):
    if click_data is None:
        return "**Select a city to see details.**"

    city = click_data['points'][0]['location']
    selected = city_counts[city_counts['City'] == city]

    if selected.empty:
        return "**No details available for this city.**"

    selected = selected.iloc[0]
    return f"**City: {city}**\n\n" + format_details(selected['Victim_List'], selected['Cause_List'], selected['Date_List'])

if __name__ == '__main__':
    app.run_server(debug=True)

