from dash import Dash, dcc, html, Input, Output     # Import core Dash components and callback functions.
import json                                         # Import JSON library for handling GeoJSON or similar data formats.
import pandas as pd                                 # Import pandas for data manipulation and analysis.
import plotly.express as px                         # Import Plotly Express for creating visualizations.

# Preparing the dataset by loading the required data to perform analysis on femicide trends in Türkiye.
femicide_data = pd.read_excel(r'C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\merged_translated_femicide_df.xlsx')

# Aggregating the number of femicides per city to visualize regional differences effectively.
femicide_data['Date'] = pd.to_datetime(femicide_data['Date'], format='%d/%m/%Y', errors='coerce')
femicide_data['Year'] = femicide_data['Date'].dt.year
femicide_data['Full_Name'] = femicide_data['Name'] + ' ' + femicide_data['Surname']

city_counts = femicide_data.groupby('City').agg(
    Victim_List=('Full_Name', list),       # Displaying the detailed names of femicide victims for transparency in data representation.
    Cause_List=('Reason', list),           # Categorizing and presenting the methods or causes associated with femicides for statistical purposes.
    Date_List=('Date', list),              # Highlighting the timeline of incidents to allow temporal analysis.
    Femicide_Count=('Full_Name', 'count')  # Summarizing the total number of victims for an overview.
).reset_index()

# ---------------------------------------- Age Class Distribution ----------------------------------------------

# Cleaning and organizing the dataset for visualization and analysis.
# Ensuring the age field is numeric for accurate grouping and calculation.

def preprocess_age_column(age_column):
    # Removing ambiguous or non-numeric values to standardize the dataset.
    age_column = age_column.replace(['Unknown','<18', '>18'], None)
    # Preparing the dataset for numerical computations.
    return pd.to_numeric(age_column, errors='coerce')

# Processing the Age Column
femicide_data['Age'] = preprocess_age_column(femicide_data['Age'])

# Dividing ages into categories for simplified visualizations and analysis.
def group_ages(age_series):
    bins = [-1, 17, 25, 35, 45, 55, float('inf')]
    labels = ['Minor (<18)', 'Young Adult (18-25)', 'Early Middle Age (26-35)',
              'Middle Age (36-45)', 'Late Middle Age (46-55)', 'Senior (56+)']
    categorized = pd.cut(age_series, bins=bins, labels=labels, right=False)
    return categorized

# Structuring age data into meaningful classifications, such as young adults and seniors.
age_ranges = group_ages(femicide_data['Age'])
age_range_counts = age_ranges.value_counts()

# Separating data into two major age-based groups for focused analysis.
def classify_minor_adult(age):
    if age == '<18' or (pd.notnull(age) and age < 18):
        return 'Minor'
    elif age == '>18' or (pd.notnull(age) and age >= 18):
        return 'Adult'
    else:
        return 'Unknown'

# Reapply the function to update the "Age Class" column
femicide_data['Age Class'] = femicide_data['Age'].apply(classify_minor_adult)
age_class_counts = femicide_data['Age Class'].value_counts()

# Eliminating entries with unknown age classifications to avoid skewing results.
filtered_age_classes = femicide_data[femicide_data['Age Class'].isin(['Minor', 'Adult'])]
filtered_age_class_counts = filtered_age_classes['Age Class'].value_counts()

# Categorized Age Distribution Chart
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

# Minor/Adult Age Class Distribution Chart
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

# Importing geographic boundaries to enable spatial visualizations on the map.
geojson_path = r'C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\tr-cities-utf8.json'
with open(geojson_path, 'r', encoding='utf-8') as file:
    turkey_geojson = json.load(file)


# Initializing the application for interactive data visualization and user interaction.
app = Dash(
    __name__,
    external_stylesheets=['assets/style.css']
)

# Building an interactive map to visualize femicide incidents geographically.
map_fig = px.choropleth(
    city_counts,
    geojson=turkey_geojson,
    locations='City',
    featureidkey='properties.name',
    color='Femicide_Count',
    color_continuous_scale='Reds',
    custom_data=['Femicide_Count', 'Victim_List', 'Cause_List', 'Date_List']
)

# Enhancing usability by displaying detailed information when users hover over regions.
map_fig.update_traces(
    marker_line_width=2,
    marker_line_color='black',
    hovertemplate=(
        "<b>%{location}</b><br>"
        "Femicide Count: %{customdata[0]}<br>"
        "Click for more details<extra></extra>"
    )
)

# Restricting the map's focus to Turkey for region-specific analysis.
map_fig.update_geos(
    fitbounds="locations",
    visible=False
)

# Developing a scatter plot to display temporal and geographic trends of femicides.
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


# Starting the pie chart visualization with the entire dataset for a comprehensive view.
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
            "family": "Lato, sans-serif"  # Font 
        },
        "textposition": "inside"
    }],
    "layout": {
        "title": {
            "text": "Methods of the Killings in 2008-2024",
            "x": 0.5,  
            "xanchor": "center",
            "yanchor": "top",
            "font": {
                "size": 24,
                "family": "Lato, sans-serif",  # Font 
                "color": "black",
                "weight": "bold"
            }
        },
        "legend": {
            "title": {
                "text": "Method of the Killing",
                "font": {
                    "size": 16,
                    "family": "Lato, sans-serif"  # Font 
                }
            },
            "x": 1,
            "y": 0.5
        },
        "annotations": [
            {
                "font": {
                    "size": 20,
                    "family": "Lato, sans-serif"  # Font
                },
                "showarrow": False,
                "text": "",
                "x": 0.5,
                "y": 0.5
            }
        ]
    }
}


# Introducing a year selection tool to filter and interact with the data dynamically.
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
        'margin': '0',  
        'width': '200px',  
        'textAlign': 'center',  
        'fontFamily': 'Lato, sans-serif'
    },
)

# Layout for the Dash Application
app.layout = html.Div([
    html.H1('Türkiye Femicide Map and Analysis', style={'textAlign': 'center', 'marginBottom': '20px', 'fontFamily': 'Lato, sans-serif'}),

    # Allowing users to choose a specific year for focused data exploration.
    html.Div([
        year_selector
    ], style={
        'position': 'absolute',  
        'top': '10px',  
        'right': '10px',  
        'zIndex': 1000  
    }),

    # Structuring the interface to display detailed information and a map side by side.
    html.Div([
        # A dedicated section to present specific details about femicide cases.
        html.Div([
            dcc.Markdown(id='details', style={
                'padding': '20px',
                'borderRight': '1px solid #ddd',  # Adding a visual separator between the details panel and the map.
                'fontFamily': 'Lato, sans-serif',
                'fontSize': '16px',
                'lineHeight': '1.5',
                'height': '100%',  
                'overflowY': 'auto',
                'backgroundColor': '#f9f9f9',
                'margin': '0',  
                'boxSizing': 'border-box',  
                'textAlign': 'center'  
            })
        ], style={'flex': '1.5', 'height': '80vh', 'overflow': 'hidden'}),

        # Map
        html.Div([
            dcc.Graph(id='map', figure=map_fig, style={
                'height': '100%',  
                'width': '100%',  
                'margin': '0',  
                'boxSizing': 'border-box'  
            })
        ], style={'flex': '3.3', 'height': '80vh', 'overflow': 'hidden'})
    ], style={
        'display': 'flex',
        'border': '1px solid #ddd',  
        'borderRadius': '5px',
        'boxShadow': '0px 4px 12px rgba(0, 0, 0, 0.1)',
        'overflow': 'hidden',
        'margin': '0 auto 40px auto',  
        'width': '90%'  
    }),

    # Bottom Visuals (Scatter and Pie Chart)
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

    # Age Distribution Panel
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
            }),
            dcc.Graph(id='fig_age_classes', style={
                'flex': '1',
                'padding': '10px',
            }),
        ], style={
            'display': 'flex',
            'justifyContent': 'space-between',
            'alignItems': 'center',
        }),
    ], style={
        'margin': '0 auto',  
        'marginLeft': '5%', 
        'marginRight': '6.5%',  
        'width': '88.5%',  
        'border': '1px solid #ddd',
        'borderRadius': '5px',
        'padding': '10px',
        'boxShadow': '0px 4px 12px rgba(0, 0, 0, 0.1)',
    })
])

# Functionality to dynamically update the details panel based on user interaction.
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

    # Narrowing down the dataset to a specific year based on the user's selection.
    if selected_year:
        selected_data = femicide_data[(femicide_data['City'] == city) & (femicide_data['Year'] == selected_year)]
    else:
        selected_data = femicide_data[femicide_data['City'] == city]

    if selected_data.empty:
        return f"**No data available for {city} in {selected_year if selected_year else 'all years'}.**"

    # Producing detailed textual information about femicides based on the filtered dataset.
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
    # If no year is selected, display all data.
    if not selected_year:
        filtered_data = city_counts
    else:
        # Dynamically filtering the dataset based on the year input.
        filtered_data = femicide_data[femicide_data['Year'] == selected_year].groupby('City').agg(
            Victim_List=('Full_Name', list),
            Cause_List=('Reason', list),
            Date_List=('Date', list),
            Femicide_Count=('Full_Name', 'count')
        ).reset_index()

        # Completing Missing Cities
        all_cities = pd.DataFrame({'City': city_counts['City']})  # # Retrieve all cities
        filtered_data = pd.merge(all_cities, filtered_data, on='City', how='left')  # Merge cities with filtered data
        filtered_data['Femicide_Count'] = filtered_data['Femicide_Count'].fillna(0)  # Replace missing values with 0
        filtered_data['Victim_List'] = filtered_data['Victim_List'].fillna('').apply(list)
        filtered_data['Cause_List'] = filtered_data['Cause_List'].fillna('').apply(list)
        filtered_data['Date_List'] = filtered_data['Date_List'].fillna('').apply(list)

    # Refreshing the map visualization to reflect the filtered dataset.
    updated_map_fig = px.choropleth(
        filtered_data,
        geojson=turkey_geojson,
        locations='City',
        featureidkey='properties.name',
        color='Femicide_Count',
        color_continuous_scale='Reds',
        custom_data=['Femicide_Count', 'Victim_List', 'Cause_List', 'Date_List']
    )

    # Adjusting the visual settings of the map for clarity and user focus.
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
    Input('year_selector', 'value')  # Will be updated based on the year selector.
)
def update_pie_chart(selected_year):
    # Filter data based on the selected year.
    if selected_year:
        femicide_data_filtered = femicide_data[femicide_data['Year'] == selected_year]
    else:
        femicide_data_filtered = femicide_data

    # Group and count data by the method of killing.
    method_counts = femicide_data_filtered['Method of killing'].value_counts()

    # Calculate the total number of cases to determine percentages.
    total_count = method_counts.sum()

    # Create hover texts in the format "%52.8 Firearm, 205 Women".
    hover_texts = [
        f"{(count / total_count * 100):.1f}% {method}<br>{count} Women"
        for method, count in zip(method_counts.index, method_counts.values)
    ]

    # Prepare data for the pie chart
    pie_chart = {
        'data': [dict(
            labels=method_counts.index,     # Prepare data for the pie chart.
            values=method_counts.values,    # Values corresponding to each method.
            type='pie',                     # Define chart type as pie.
            hole=0.3,                       # Create a donut chart with a 30% hole.
            textinfo='label+percent',       # Show labels and percentages inside the pie chart.
            textposition='inside',          # Position text inside the chart.
            hoverinfo='text',               # Use custom hover text for better user experience.
            text=hover_texts                # Custom hover text with percentage and counts.
        )],
        'layout': dict(
            # Define the chart title dynamically based on the selected year.
            title={
                'text': f"Methods of the Killings in {selected_year if selected_year else '2008-2024'}",
                'x': 0.5,                           # Center align the title
                'xanchor': 'center',    
                'font': {
                    'size': 24,                     # Title font size.
                    'family': 'Lato, sans-serif',   # Font family for consistency.
                    'weight': 'bold'                # Make the title bold.
                }
            },
            # Configure the legend for the chart.
            legend=dict(
                title={
                    'text': "Method of Killing",       # Legend title.
                    'font': {
                        'size': 16,                    # Legend title font size.
                        'family': 'Lato, sans-serif',  # Font family for legend.
                        'weight': 'normal'             # Normal font weight for readability.
                    }
                },
                x=1,     # Normal font weight for readability.
                y=0.5    # Align the legend vertically in the middle.
            )
        )

    }

    return pie_chart

# @app.callback(
#     [Output('fig_categorized_ages', 'figure'),
#      Output('fig_age_classes', 'figure'),
#      Output('age_distribution_title', 'children')],     # Added a new Output for title update
#     [Input('year_selector', 'value')]
# )
# def update_age_distribution(selected_year):
#     if selected_year:
#         # Filter data based on the selected year or use all data if no year is selected
#         filtered_data = femicide_data[femicide_data['Year'] == selected_year]  # Filter data for the selected year.
#         title_text = f"Femicide Age Class Distribution in {selected_year}"     # Set title dynamically for the selected year.
#     else:
#         # Use all data for all years.
#         filtered_data = femicide_data
#         title_text = "Femicide Age Class Distribution in 2008-2024"            # Set default title.

#     # Generate updated data for age ranges.
#     age_ranges = group_ages(filtered_data['Age'])       # Group age data into predefined categories.
#     age_range_counts = age_ranges.value_counts()        # Count occurrences in each category.

#     # Generate updated data for Minor/Adult categories, excluding "Unknown".
#     filtered_age_classes = filtered_data[filtered_data['Age Class'].isin(['Minor', 'Adult'])]
#     age_class_counts = filtered_age_classes['Age Class'].value_counts()     # Count occurrences for Minor and Adult categories.

#     # Create updated pie chart for categorized age distribution.
#     fig_categorized_ages = px.pie(
#         values=age_range_counts.values,         # Values for the pie chart.
#         names=age_range_counts.index,           # Labels for each category.
#         title="Categorized Age Distribution",   # Chart title.
#         hole=0.4                                # Donut chart with 40% hole.
#     )
#     fig_categorized_ages.update_traces(textposition="inside", hovertemplate='%{label}<br>%{value} Women')
#     # Create updated pie chart for Minor/Adult age class distribution.
#     fig_age_classes = px.pie(
#         values=age_class_counts.values,                 # Values for the pie chart.
#         names=age_class_counts.index,                   # Labels for each category.
#         title="Age Class Distribution (Minor/Adult)",   # Chart title.
#         hole=0.4                                        # Donut chart with 40% hole.
#     )
#     fig_age_classes.update_traces(textposition="inside", hovertemplate='%{label}<br>%{value} Women')
    
#     # Return the updated figures and the dynamically generated title
#     return fig_categorized_ages, fig_age_classes, title_text 

@app.callback(
    [Output('fig_categorized_ages', 'figure'),
     Output('fig_age_classes', 'figure'),
     Output('age_distribution_title', 'children')],
    [Input('year_selector', 'value')]
)
def update_age_distribution(selected_year):
    if selected_year:
        filtered_data = femicide_data[femicide_data['Year'] == selected_year]
        title_text = f"Femicide Age Class Distribution in {selected_year}"
    else:
        filtered_data = femicide_data
        title_text = "Femicide Age Class Distribution in 2008-2024"

    # Recompute age ranges
    age_ranges = group_ages(filtered_data['Age'])
    age_range_counts = age_ranges.value_counts()

    # Recompute Minor/Adult categories
    filtered_age_classes = filtered_data[filtered_data['Age Class'].isin(['Minor', 'Adult'])]
    age_class_counts = filtered_age_classes['Age Class'].value_counts()

    # Update categorized age distribution figure
    fig_categorized_ages = px.pie(
        values=age_range_counts.values,
        names=age_range_counts.index,
        title="Categorized Age Distribution",
        hole=0.4
    )
    fig_categorized_ages.update_traces(textposition="inside", hovertemplate='%{label}<br>%{value} Women')

    # Update Minor/Adult age class distribution figure
    fig_age_classes = px.pie(
        values=age_class_counts.values,
        names=age_class_counts.index,
        title="Age Class Distribution (Minor/Adult)",
        hole=0.4
    )
    fig_age_classes.update_traces(textposition="inside", hovertemplate='%{label}<br>%{value} Women')

    return fig_categorized_ages, fig_age_classes, title_text


if __name__ == '__main__':          # Ensure the script runs only when executed directly.
    app.run_server(debug=True)      # Start the Dash server in debug mode for development.
