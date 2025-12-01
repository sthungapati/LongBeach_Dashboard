"""
Long Beach Demographic Dashboard
Interactive dashboard for visualizing Long Beach population demographics
"""
from shiny import App, render, ui, reactive
from shinywidgets import output_widget, render_widget
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from data_processor import load_and_process_data, get_combined_data

# Load data on startup
print("Loading data...")
data_dict = load_and_process_data()
combined_data = get_combined_data(data_dict)

# Colorblind-friendly color palette
COLORS = {
    'primary': '#1f77b4',
    'secondary': '#ff7f0e',
    'tertiary': '#2ca02c',
    'quaternary': '#d62728',
    'quinary': '#9467bd',
    'senary': '#8c564b',
    'septenary': '#e377c2',
    'octonary': '#7f7f7f'
}

# Colorblind-friendly palette for race/ethnicity
RACE_COLORS = {
    'Hispanic/Latino': '#1f77b4',
    'White': '#ff7f0e',
    'Asian': '#2ca02c',
    'Black/African American': '#d62728',
    'Multiracial': '#9467bd'
}

def get_available_filters():
    """Get available filter options from data"""
    filters = {
        'years': [],
        'zip_codes': [],
        'genders': [],
        'races': [],
        'ages': []
    }
    
    if not combined_data.empty:
        if 'Year' in combined_data.columns:
            filters['years'] = sorted(combined_data['Year'].dropna().unique().tolist())
        if 'ZIP' in combined_data.columns:
            filters['zip_codes'] = sorted([str(z) for z in combined_data['ZIP'].dropna().unique()])
        if 'Gender' in combined_data.columns:
            filters['genders'] = sorted([g for g in combined_data['Gender'].dropna().unique() if g])
        if 'Race/Ethnicity' in combined_data.columns:
            filters['races'] = sorted([r for r in combined_data['Race/Ethnicity'].dropna().unique() if r])
        if 'Age' in combined_data.columns:
            filters['ages'] = sorted([a for a in combined_data['Age'].dropna().unique() if a])
    
    return filters

filters = get_available_filters()

# UI
app_ui = ui.page_fluid(
    ui.tags.head(
        ui.tags.title("Long Beach Demographic Dashboard"),
        ui.tags.style("""
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background-color: #f5f5f5;
            }
            .main-header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 20px;
                margin-bottom: 20px;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }
            .filter-panel {
                background: white;
                padding: 20px;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                margin-bottom: 20px;
            }
            .chart-container {
                background: white;
                padding: 20px;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                margin-bottom: 20px;
            }
        """)
    ),
    ui.div(
        {"class": "main-header"},
        ui.h2("Long Beach Department of Health and Human Services"),
        ui.h3("Demographic Profile Dashboard"),
        ui.p("Comprehensive population estimates by age, gender, race/ethnicity, and ZIP code")
    ),
    
    ui.layout_sidebar(
        ui.sidebar(
            {"class": "filter-panel"},
            ui.h4("Filters"),
            
            ui.input_select(
                "year_filter",
                "Year",
                choices={str(y): str(y) for y in filters['years']} if filters['years'] else {"all": "All Years"},
                selected=str(filters['years'][-1]) if filters['years'] else "all"
            ),
            
            ui.input_select(
                "zip_filter",
                "ZIP Code",
                choices={"all": "All ZIP Codes", **{z: z for z in filters['zip_codes']}},
                selected="all"
            ),
            
            ui.input_checkbox_group(
                "gender_filter",
                "Gender",
                choices={g: g for g in filters['genders']} if filters['genders'] else {},
                selected=filters['genders'] if filters['genders'] else []
            ),
            
            ui.input_checkbox_group(
                "race_filter",
                "Race/Ethnicity",
                choices={r: r for r in filters['races']} if filters['races'] else {},
                selected=filters['races'] if filters['races'] else []
            ),
            
            ui.input_select(
                "age_filter",
                "Age Group",
                choices={"all": "All Ages", **{a: a for a in filters['ages']}},
                selected="all"
            ),
            
            ui.hr(),
            ui.h5("Export Data"),
            ui.download_button("download_data", "Download Filtered Data (CSV)", class_="btn-primary"),
            open="always"
        ),
        
        ui.div(
            ui.navset_tab(
                ui.nav_panel("Overview",
                    ui.div(
                        {"class": "chart-container"},
                        ui.h4("Population Trends Over Time"),
                        output_widget("trend_chart")
                    ),
                    ui.div(
                        {"class": "chart-container"},
                        ui.h4("Population by Race/Ethnicity"),
                        output_widget("race_chart")
                    ),
                    ui.div(
                        {"class": "chart-container"},
                        ui.h4("Population by Gender"),
                        output_widget("gender_chart")
                    ),
                    ui.div(
                        {"class": "chart-container"},
                        ui.h4("Population by Age Group"),
                        output_widget("age_chart")
                    )
                ),
                ui.nav_panel("ZIP Code Analysis",
                    ui.div(
                        {"class": "chart-container"},
                        ui.h4("Population by ZIP Code"),
                        output_widget("zip_chart")
                    ),
                    ui.div(
                        {"class": "chart-container"},
                        ui.h4("ZIP Code Comparison"),
                        output_widget("zip_comparison")
                    )
                ),
                ui.nav_panel("Demographics",
                    ui.div(
                        {"class": "chart-container"},
                        ui.h4("Age Distribution"),
                        output_widget("age_distribution")
                    ),
                    ui.div(
                        {"class": "chart-container"},
                        ui.h4("Gender Distribution"),
                        output_widget("gender_distribution")
                    ),
                    ui.div(
                        {"class": "chart-container"},
                        ui.h4("Race/Ethnicity Distribution"),
                        output_widget("race_distribution")
                    )
                ),
                ui.nav_panel("Data Table",
                    ui.div(
                        {"class": "chart-container"},
                        ui.h4("Filtered Data"),
                        ui.output_table("data_table")
                    )
                )
            )
        )
    )
)

def server(input, output, session):
    """Server logic"""
    
    @reactive.Calc
    def filtered_data():
        """Filter data based on user inputs"""
        df = combined_data.copy()
        
        if df.empty:
            return df
        
        # Filter by year
        if input.year_filter() != "all":
            try:
                year = int(input.year_filter())
                df = df[df['Year'] == year]
            except:
                pass
        
        # Filter by ZIP
        if input.zip_filter() != "all" and 'ZIP' in df.columns:
            df = df[df['ZIP'] == input.zip_filter()]
        
        # Filter by gender
        if input.gender_filter():
            if 'Gender' in df.columns:
                df = df[df['Gender'].isin(input.gender_filter())]
        
        # Filter by race
        if input.race_filter():
            if 'Race/Ethnicity' in df.columns:
                df = df[df['Race/Ethnicity'].isin(input.race_filter())]
        
        # Filter by age
        if input.age_filter() != "all" and 'Age' in df.columns:
            df = df[df['Age'] == input.age_filter()]
        
        return df
    
    @output
    @render_widget
    def trend_chart():
        """Population trends over time - shows all years regardless of year filter"""
        # For trend chart, we want to show all years to see the trend
        # So we use the full dataset, but apply other filters
        df = combined_data.copy()
        
        if df.empty or 'Year' not in df.columns:
            fig = create_empty_chart("No data available")
        else:
            # Apply filters except year filter (for trend we need all years)
            # Filter by ZIP
            if input.zip_filter() != "all" and 'ZIP' in df.columns:
                df = df[df['ZIP'] == input.zip_filter()]
            
            # Filter by gender
            if input.gender_filter():
                if 'Gender' in df.columns:
                    df = df[df['Gender'].isin(input.gender_filter())]
            
            # Filter by race
            if input.race_filter():
                if 'Race/Ethnicity' in df.columns:
                    df = df[df['Race/Ethnicity'].isin(input.race_filter())]
            
            # Filter by age
            if input.age_filter() != "all" and 'Age' in df.columns:
                df = df[df['Age'] == input.age_filter()]
            
            # Ensure Year and Population are numeric
            df['Year'] = pd.to_numeric(df['Year'], errors='coerce')
            df['Population'] = pd.to_numeric(df['Population'], errors='coerce')
            df = df.dropna(subset=['Year', 'Population'])
            
            if df.empty:
                fig = create_empty_chart("No valid data available")
            else:
                # Aggregate by year
                yearly = df.groupby('Year')['Population'].sum().reset_index()
                yearly = yearly.sort_values('Year')
                
                # Ensure we have data points
                if len(yearly) == 0:
                    fig = create_empty_chart("No data points to display")
                elif len(yearly) == 1:
                    # If only one year, show a bar chart instead
                    fig = px.bar(
                        yearly,
                        x='Year',
                        y='Population',
                        title='Population Trends Over Time (Single Year Selected)',
                        labels={'Population': 'Total Population', 'Year': 'Year'},
                        color_discrete_sequence=[COLORS['primary']]
                    )
                    fig.update_layout(
                        plot_bgcolor='white',
                        paper_bgcolor='white',
                        font=dict(size=12),
                        height=400
                    )
                else:
                    fig = px.line(
                        yearly,
                        x='Year',
                        y='Population',
                        title='Population Trends Over Time',
                        labels={'Population': 'Total Population', 'Year': 'Year'},
                        color_discrete_sequence=[COLORS['primary']],
                        markers=True
                    )
                    fig.update_traces(line_width=3, marker_size=10, mode='lines+markers')
                    fig.update_layout(
                        plot_bgcolor='white',
                        paper_bgcolor='white',
                        font=dict(size=12),
                        height=400,
                        xaxis=dict(type='linear', dtick=1)  # Ensure integer years
                    )
        
        return fig
    
    @output
    @render_widget
    def race_chart():
        """Population by race/ethnicity"""
        df = filtered_data()
        
        if df.empty or 'Race/Ethnicity' not in df.columns:
            fig = create_empty_chart("No race/ethnicity data available")
        else:
            # Filter out None/NaN values
            race_df = df[df['Race/Ethnicity'].notna()]
            if race_df.empty:
                fig = create_empty_chart("No race/ethnicity data available for selected filters")
            else:
                race_data = race_df.groupby('Race/Ethnicity')['Population'].sum().reset_index()
                race_data = race_data.sort_values('Population', ascending=False)
                
                fig = px.bar(
                    race_data,
                    x='Race/Ethnicity',
                    y='Population',
                    title='Population by Race/Ethnicity',
                    labels={'Population': 'Total Population', 'Race/Ethnicity': 'Race/Ethnicity'},
                    color='Race/Ethnicity',
                    color_discrete_map=RACE_COLORS
                )
                fig.update_layout(
                    plot_bgcolor='white',
                    paper_bgcolor='white',
                    showlegend=False,
                    xaxis_tickangle=-45,
                    height=400
                )
        
        return fig
    
    @output
    @render_widget
    def gender_chart():
        """Population by gender"""
        df = filtered_data()
        
        if df.empty or 'Gender' not in df.columns:
            fig = create_empty_chart("No gender data available")
        else:
            # Filter out None/NaN values
            gender_df = df[df['Gender'].notna()]
            if gender_df.empty:
                fig = create_empty_chart("No gender data available for selected filters")
            else:
                gender_data = gender_df.groupby('Gender')['Population'].sum().reset_index()
                
                fig = px.pie(
                    gender_data,
                    values='Population',
                    names='Gender',
                    title='Population by Gender',
                    color_discrete_sequence=[COLORS['primary'], COLORS['secondary']]
                )
                fig.update_traces(textposition='inside', textinfo='percent+label')
                fig.update_layout(
                    plot_bgcolor='white',
                    paper_bgcolor='white',
                    height=400
                )
        
        return fig
    
    @output
    @render_widget
    def age_chart():
        """Population by age group"""
        df = filtered_data()
        
        if df.empty or 'Age' not in df.columns:
            fig = create_empty_chart("No age data available")
        else:
            # Filter out None/NaN and 'Total' for better visualization
            age_df = df[(df['Age'].notna()) & (df['Age'] != 'Total')]
            if age_df.empty:
                # If no specific ages, use all including Total
                age_df = df[df['Age'].notna()]
            
            if age_df.empty:
                fig = create_empty_chart("No age data available for selected filters")
            else:
                age_data = age_df.groupby('Age')['Population'].sum().reset_index()
                # Sort by age order
                age_order = ['Under 5 years', '5 to 9 years', '10 to 14 years', '15 to 17 years',
                            '18 and 19 years', '20 to 24 years', '25 to 29 years', '30 to 34 years',
                            '35 to 39 years', '40 to 44 years', '45 to 49 years', '50 to 54 years',
                            '55 to 59 years', '60 to 64 years', '65 to 69 years', '70 to 74 years',
                            '75 to 79 years', '80 to 84 years', '85 and over', 'Total']
                age_data['Age_Order'] = age_data['Age'].apply(lambda x: age_order.index(x) if x in age_order else 999)
                age_data = age_data.sort_values('Age_Order')
                
                fig = px.bar(
                    age_data,
                    x='Age',
                    y='Population',
                    title='Population by Age Group',
                    labels={'Population': 'Total Population', 'Age': 'Age Group'},
                    color_discrete_sequence=[COLORS['primary']]
                )
                fig.update_layout(
                    plot_bgcolor='white',
                    paper_bgcolor='white',
                    xaxis_tickangle=-45,
                    height=400
                )
        
        return fig
    
    @output
    @render_widget
    def zip_chart():
        """Population by ZIP code"""
        df = filtered_data()
        
        if df.empty or 'ZIP' not in df.columns:
            fig = create_empty_chart("No ZIP code data available")
        else:
            zip_data = df.groupby('ZIP')['Population'].sum().reset_index()
            zip_data = zip_data.sort_values('Population', ascending=False)
            
            fig = px.bar(
                zip_data,
                x='ZIP',
                y='Population',
                title='Population by ZIP Code',
                labels={'Population': 'Total Population', 'ZIP': 'ZIP Code'},
                color_discrete_sequence=[COLORS['tertiary']]
            )
            fig.update_layout(
                plot_bgcolor='white',
                paper_bgcolor='white',
                xaxis_tickangle=-45,
                height=500
            )
        
        return fig
    
    @output
    @render_widget
    def zip_comparison():
        """ZIP code comparison"""
        df = filtered_data()
        
        if df.empty or 'ZIP' not in df.columns:
            fig = create_empty_chart("No ZIP code data available")
        else:
            # Top 10 ZIP codes
            zip_data = df.groupby('ZIP')['Population'].sum().reset_index()
            top_zips = zip_data.nlargest(10, 'Population')
            
            fig = px.bar(
                top_zips,
                x='Population',
                y='ZIP',
                orientation='h',
                title='Top 10 ZIP Codes by Population',
                labels={'Population': 'Total Population', 'ZIP': 'ZIP Code'},
                color_discrete_sequence=[COLORS['quaternary']]
            )
            fig.update_layout(
                plot_bgcolor='white',
                paper_bgcolor='white',
                height=500
            )
        
        return fig
    
    @output
    @render_widget
    def age_distribution():
        """Age distribution"""
        df = filtered_data()
        
        if df.empty or 'Age' not in df.columns:
            fig = create_empty_chart("No age data available")
        else:
            age_data = df.groupby('Age')['Population'].sum().reset_index()
            age_data = age_data[age_data['Age'] != 'Total']
            
            if age_data.empty:
                fig = create_empty_chart("No age data available for selected filters")
            else:
                fig = px.histogram(
                    age_data,
                    x='Age',
                    y='Population',
                    title='Age Distribution',
                    labels={'Population': 'Total Population', 'Age': 'Age Group'},
                    color_discrete_sequence=[COLORS['quinary']]
                )
                fig.update_layout(
                    plot_bgcolor='white',
                    paper_bgcolor='white',
                    xaxis_tickangle=-45,
                    height=400
                )
        
        return fig
    
    @output
    @render_widget
    def gender_distribution():
        """Gender distribution"""
        df = filtered_data()
        
        if df.empty or 'Gender' not in df.columns:
            fig = create_empty_chart("No gender data available")
        else:
            gender_df = df[df['Gender'].notna()]
            if gender_df.empty:
                fig = create_empty_chart("No gender data available for selected filters")
            else:
                gender_data = gender_df.groupby('Gender')['Population'].sum().reset_index()
                
                fig = px.bar(
                    gender_data,
                    x='Gender',
                    y='Population',
                    title='Gender Distribution',
                    labels={'Population': 'Total Population', 'Gender': 'Gender'},
                    color='Gender',
                    color_discrete_sequence=[COLORS['primary'], COLORS['secondary']]
                )
                fig.update_layout(
                    plot_bgcolor='white',
                    paper_bgcolor='white',
                    showlegend=False,
                    height=400
                )
        
        return fig
    
    @output
    @render_widget
    def race_distribution():
        """Race/ethnicity distribution"""
        df = filtered_data()
        
        if df.empty or 'Race/Ethnicity' not in df.columns:
            fig = create_empty_chart("No race/ethnicity data available")
        else:
            race_df = df[df['Race/Ethnicity'].notna()]
            if race_df.empty:
                fig = create_empty_chart("No race/ethnicity data available for selected filters")
            else:
                race_data = race_df.groupby('Race/Ethnicity')['Population'].sum().reset_index()
                
                fig = px.pie(
                    race_data,
                    values='Population',
                    names='Race/Ethnicity',
                    title='Race/Ethnicity Distribution',
                    color='Race/Ethnicity',
                    color_discrete_map=RACE_COLORS
                )
                fig.update_traces(textposition='inside', textinfo='percent+label')
                fig.update_layout(
                    plot_bgcolor='white',
                    paper_bgcolor='white',
                    height=500
                )
        
        return fig
    
    @output
    @render.table
    def data_table():
        """Display filtered data table"""
        df = filtered_data()
        
        if df.empty:
            return pd.DataFrame({"Message": ["No data available for selected filters"]})
        
        # Select relevant columns
        cols = []
        for col in ['Year', 'ZIP', 'Gender', 'Race/Ethnicity', 'Age', 'Population']:
            if col in df.columns:
                cols.append(col)
        
        display_df = df[cols].copy()
        
        # Format numbers
        if 'Population' in display_df.columns:
            display_df['Population'] = display_df['Population'].apply(lambda x: f"{x:,.0f}" if pd.notna(x) else "")
        
        return display_df.head(1000)  # Limit to 1000 rows for performance
    
    @session.download(filename="long_beach_demographics.csv")
    def download_data():
        """Download filtered data as CSV"""
        df = filtered_data()
        
        if df.empty:
            df = pd.DataFrame({"Message": ["No data available for selected filters"]})
        
        return df.to_csv(index=False)

def create_empty_chart(message):
    """Create an empty chart with a message"""
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        xref="paper", yref="paper",
        x=0.5, y=0.5,
        showarrow=False,
        font=dict(size=16, color="gray")
    )
    fig.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        height=400,
        xaxis=dict(showgrid=False, showticklabels=False),
        yaxis=dict(showgrid=False, showticklabels=False)
    )
    return fig

app = App(app_ui, server)

