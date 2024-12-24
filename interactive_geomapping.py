import json
import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

# Veriyi yükleyin
df = pd.read_csv(r'C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\merged_femicide_df.csv')

# Şehir bazında toplam cinayet sayılarını hesaplayın ve detayları ekleyin
city_counts = df.groupby('City').agg(
    Victim_List=('Name', list),  # Ölen kadınların isimlerini listele
    Cause_List=('Reason', list),  # Öldürülme şekillerini listele
    Femicide_Count=('Name', 'count')  # Öldürülen kişi sayısı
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
    title='Türkiye Femicide Map (2008-2024)',
    custom_data=['Femicide_Count', 'Victim_List', 'Cause_List']  # Özel veriler olarak isimleri ve öldürülme şekillerini ekle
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
    dcc.Graph(id='map', figure=fig),
    dcc.Markdown(id='details', style={
        'padding': '20px',
        'border': '1px solid black',
        'margin': '20px',
        'fontSize': '16px',
        'lineHeight': '1.5',
        'maxHeight': '300px',
        'overflowY': 'auto',
        'backgroundColor': '#f9f9f9'
    })
])


def format_details(victim_list, cause_list):
    details = "**Details**\n\n"
    details += "| Victim       | Cause       |\n"
    details += "|--------------|-------------|\n"
    for victim, cause in zip(victim_list, cause_list):
        details += f"| {victim} | {cause} |\n"
    return details


@app.callback(
    Output('details', 'children'),
    Input('map', 'clickData')
)
def display_details(click_data):
    if click_data is None:
        return "<b>Select a city to see details.</b>"

    city = click_data['points'][0]['location']
    selected = city_counts[city_counts['City'] == city]

    if selected.empty:
        return "<b>No details available for this city.</b>"

    selected = selected.iloc[0]
    return f"<b>City:</b> {city}<br><br>" + format_details(selected['Victim_List'], selected['Cause_List'])

if __name__ == '__main__':
    app.run_server(debug=True)
