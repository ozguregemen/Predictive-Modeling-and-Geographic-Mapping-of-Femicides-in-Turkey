# Predictive Modeling and Geographic Mapping of Femicides in Turkey

This repository is dedicated to analyzing femicides in Turkey through data preprocessing, predictive modeling, and geographic mapping. The project aims to support preventive measures and enhance public awareness regarding femicides. It combines advanced data science techniques with interactive visualization tools to provide a comprehensive overview of the issue.

## Overview

### Key Features

- **Data Integration and Cleaning**: Consolidates data from various sources while resolving inconsistencies and ensuring accurate information.
- **Exploratory Data Analysis (EDA)**: Offers insights into the prevalence and patterns of femicides in Turkey.
- **Machine Learning Models**: Predicts femicide risk based on socioeconomic and geographic factors.
- **Geographic Mapping**: Visualizes femicides across Turkey to identify hotspots and regional trends.
- **Interactive Dashboards**: Allows users to explore data dynamically and view detailed statistics for each region.

## Components

### 1. Data Preparation
- **Data Cleaning**: Handles missing values, resolves duplicates, and normalizes city names.
- **Translation**: Translates Turkish labels into English for better accessibility.
- **Merging**: Combines datasets while preserving unique and relevant information.

### 2. Data Analysis
- **Age Distribution**: Analyzes victim age groups and their relationship to femicide rates.
- **Reasons for Femicides**: Categorizes motives, including domestic disputes, financial reasons, and honor-related violence.
- **Perpetrator Analysis**: Profiles perpetrators based on their relationship to victims and their statuses post-incident.

### 3. Predictive Modeling
- Utilizes machine learning algorithms to identify high-risk areas and timeframes.
- Conducts time series analysis to forecast future trends using tools like ARIMA and Prophet.

### 4. Visualization
- **Interactive Maps**: Displays femicide counts geographically using Folium and Plotly.
- **Graphs and Charts**: Provides insights into key variables through bar charts, pie charts, and scatter plots.
- **Dash Application**: Enables dynamic exploration of data and visualizations.

## How It Works

### Technologies Used
- **Programming Language**: Python
- **Libraries**: Pandas, NumPy, Geopandas, Folium, Plotly, Dash, Scikit-learn, Matplotlib, Seaborn
- **Data Sources**: Datasets include detailed records of femicides compiled from multiple public and private databases.

### Execution Steps
1. Clone the repository:
   ```bash
   git clone https://github.com/your-repo-name
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the data preparation script:
   ```bash
   python data_preparation.py
   ```
4. Launch the Dash application:
   ```bash
   python app.py
   ```

## Results

The project highlights significant correlations between geographic regions and femicide rates. The predictive models offer actionable insights for policymakers and NGOs to target interventions effectively. The geographic mapping provides a user-friendly platform for exploring the distribution and underlying factors of femicides.

## Future Scope

- Expanding the dataset to include global femicide data for comparative analysis.
- Enhancing the predictive model with more socioeconomic variables.
- Incorporating natural language processing (NLP) for analyzing victim testimonies and case descriptions.

## Contributing

Contributions to this repository are welcome. Please submit a pull request or open an issue for discussions about new features or improvements.

## Acknowledgments

This work is supported by [Name of University/Organization]. Special thanks to collaborators and data providers for their valuable contributions.

---

For more information, visit [Project Website/Contact Details].

