"""
Long Beach Demographic Dashboard - Redesigned with Grid Layout
Interactive dashboard for visualizing Long Beach population demographics
"""
from shiny import App, render, ui, reactive
from shinywidgets import output_widget, render_widget
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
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
    'sextary': '#8c564b',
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
            zips = combined_data['ZIP'].dropna().unique()
            # Filter for valid 5-digit ZIP codes
            valid_zips = [str(z) for z in zips if pd.notna(z) and str(z).isdigit() and len(str(z)) == 5]
            filters['zip_codes'] = sorted(valid_zips)
        if 'Gender' in combined_data.columns:
            filters['genders'] = sorted([g for g in combined_data['Gender'].dropna().unique() if g])
        if 'Race/Ethnicity' in combined_data.columns:
            filters['races'] = sorted([r for r in combined_data['Race/Ethnicity'].dropna().unique() if r])
        if 'Age' in combined_data.columns:
            filters['ages'] = sorted([a for a in combined_data['Age'].dropna().unique() if a])
    
    return filters

filters = get_available_filters()

# UI with grid layout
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
            .chart-card {
                background: white;
                padding: 20px;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                margin-bottom: 20px;
                height: 100%;
            }
            .stats-card {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 20px;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                text-align: center;
            }
            .stats-value {
                font-size: 2.5em;
                font-weight: bold;
                margin: 10px 0;
            }
            .stats-label {
                font-size: 1.1em;
                opacity: 0.9;
            }
            .grid-container {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                gap: 20px;
                margin-bottom: 20px;
            }
            .grid-2col {
                display: grid;
                grid-template-columns: repeat(2, 1fr);
                gap: 20px;
                margin-bottom: 20px;
            }
            .grid-3col {
                display: grid;
                grid-template-columns: repeat(3, 1fr);
                gap: 20px;
                margin-bottom: 20px;
            }
            .empty-state {
                text-align: center;
                padding: 40px;
                color: #999;
            }
            .empty-state-icon {
                font-size: 4em;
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
                ui.nav_panel("Dashboard",
                    # Summary Statistics Cards
                    ui.div(
                        {"class": "grid-3col"},
                        ui.div(
                            {"class": "stats-card"},
                            ui.div({"class": "stats-label"}, "Total Population"),
                            ui.div({"class": "stats-value"}, ui.output_text("total_population"))
                        ),
                        ui.div(
                            {"class": "stats-card"},
                            ui.div({"class": "stats-label"}, "Number of ZIP Codes"),
                            ui.div({"class": "stats-value"}, ui.output_text("zip_count"))
                        ),
                        ui.div(
                            {"class": "stats-card"},
                            ui.div({"class": "stats-label"}, "Selected Year"),
                            ui.div({"class": "stats-value"}, ui.output_text("selected_year"))
                        )
                    ),
                    
                    # Main Charts Grid
                    ui.div(
                        {"class": "grid-2col"},
                        ui.div(
                            {"class": "chart-card"},
                            ui.h4("Population Trends Over Time"),
                            output_widget("trend_chart")
                        ),
                        ui.div(
                            {"class": "chart-card"},
                            ui.h4("Population by Gender"),
                            output_widget("gender_chart")
                        )
                    ),
                    
                    ui.div(
                        {"class": "grid-2col"},
                        ui.div(
                            {"class": "chart-card"},
                            ui.h4("Population by Race/Ethnicity"),
                            output_widget("race_chart")
                        ),
                        ui.div(
                            {"class": "chart-card"},
                            ui.h4("Population by Age Group"),
                            output_widget("age_chart")
                        )
                    ),
                    
                    ui.div(
                        {"class": "chart-card"},
                        ui.h4("Population by ZIP Code"),
                        output_widget("zip_chart")
                    )
                ),
                
                ui.nav_panel("ZIP Code Analysis",
                    ui.div(
                        {"class": "grid-2col"},
                        ui.div(
                            {"class": "chart-card"},
                            ui.h4("Population by ZIP Code"),
                            output_widget("zip_chart_detail")
                        ),
                        ui.div(
                            {"class": "chart-card"},
                            ui.h4("Top 10 ZIP Codes"),
                            output_widget("zip_comparison")
                        )
                    )
                ),
                
                ui.nav_panel("Demographics",
                    ui.div(
                        {"class": "grid-2col"},
                        ui.div(
                            {"class": "chart-card"},
                            ui.h4("Age Distribution"),
                            output_widget("age_distribution")
                        ),
                        ui.div(
                            {"class": "chart-card"},
                            ui.h4("Gender Distribution"),
                            output_widget("gender_distribution")
                        )
                    ),
                    ui.div(
                        {"class": "chart-card"},
                        ui.h4("Race/Ethnicity Distribution"),
                        output_widget("race_distribution")
                    )
                ),
                
                ui.nav_panel("Data Table",
                    ui.div(
                        {"class": "chart-card"},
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
    @render.text
    def total_population():
        """Total population statistic"""
        df = filtered_data()
        if df.empty or 'Population' not in df.columns:
            return "N/A"
        total = df['Population'].sum()
        if total >= 1_000_000:
            return f"{total/1_000_000:.2f}M"
        elif total >= 1_000:
            return f"{total/1_000:.1f}K"
        else:
            return f"{total:,.0f}"
    
    @output
    @render.text
    def zip_count():
        """Number of ZIP codes"""
        df = filtered_data()
        if df.empty or 'ZIP' not in df.columns:
            return "0"
        zips = df[df['ZIP'].notna()]['ZIP'].unique()
        valid_zips = [z for z in zips if pd.notna(z) and str(z).isdigit() and len(str(z)) == 5]
        return str(len(valid_zips))
    
    @output
    @render.text
    def selected_year():
        """Selected year"""
        return input.year_filter() if input.year_filter() != "all" else "All Years"
    
    @output
    @render_widget
    def trend_chart():
        """Population trends over time - shows all years regardless of year filter"""
        df = combined_data.copy()
        
        if df.empty or 'Year' not in df.columns:
            return create_empty_chart("No data available")
        
        # Apply filters except year filter
        if input.zip_filter() != "all" and 'ZIP' in df.columns:
            df = df[df['ZIP'] == input.zip_filter()]
        if input.gender_filter() and 'Gender' in df.columns:
            df = df[df['Gender'].isin(input.gender_filter())]
        if input.race_filter() and 'Race/Ethnicity' in df.columns:
            df = df[df['Race/Ethnicity'].isin(input.race_filter())]
        if input.age_filter() != "all" and 'Age' in df.columns:
            df = df[df['Age'] == input.age_filter()]
        
        df['Year'] = pd.to_numeric(df['Year'], errors='coerce')
        df['Population'] = pd.to_numeric(df['Population'], errors='coerce')
        df = df.dropna(subset=['Year', 'Population'])
        
        if df.empty:
            return create_empty_chart("No valid data available")
        
        yearly = df.groupby('Year')['Population'].sum().reset_index().sort_values('Year')
        
        if len(yearly) == 0:
            return create_empty_chart("No data points to display")
        elif len(yearly) == 1:
            fig = px.bar(yearly, x='Year', y='Population', title='Population Trends Over Time',
                        labels={'Population': 'Total Population', 'Year': 'Year'},
                        color_discrete_sequence=[COLORS['primary']])
            fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', font=dict(size=12), height=400)
        else:
            fig = px.line(yearly, x='Year', y='Population', title='Population Trends Over Time',
                         labels={'Population': 'Total Population', 'Year': 'Year'},
                         color_discrete_sequence=[COLORS['primary']], markers=True)
            fig.update_traces(line_width=3, marker_size=10, mode='lines+markers')
            fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', font=dict(size=12), height=400,
                            xaxis=dict(type='linear', dtick=1))
        
        return fig
    
    @output
    @render_widget
    def race_chart():
        """Population by race/ethnicity"""
        df = filtered_data()
        
        if df.empty or 'Race/Ethnicity' not in df.columns:
            return create_empty_chart("No race/ethnicity data available")
        
        race_df = df[df['Race/Ethnicity'].notna()]
        if race_df.empty:
            return create_empty_chart("No race/ethnicity data for selected filters")
        
        race_data = race_df.groupby('Race/Ethnicity')['Population'].sum().reset_index().sort_values('Population', ascending=False)
        
        fig = px.bar(race_data, x='Race/Ethnicity', y='Population', title='Population by Race/Ethnicity',
                    labels={'Population': 'Total Population', 'Race/Ethnicity': 'Race/Ethnicity'},
                    color='Race/Ethnicity', color_discrete_map=RACE_COLORS)
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', showlegend=False,
                         xaxis_tickangle=-45, height=400)
        return fig
    
    @output
    @render_widget
    def gender_chart():
        """Population by gender"""
        df = filtered_data()
        
        if df.empty or 'Gender' not in df.columns:
            return create_empty_chart("No gender data available")
        
        gender_df = df[df['Gender'].notna()]
        if gender_df.empty:
            return create_empty_chart("No gender data for selected filters")
        
        gender_data = gender_df.groupby('Gender')['Population'].sum().reset_index()
        
        fig = px.pie(gender_data, values='Population', names='Gender', title='Population by Gender',
                    color_discrete_sequence=[COLORS['primary'], COLORS['secondary']])
        fig.update_traces(textposition='inside', textinfo='percent+label')
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', height=400)
        return fig
    
    @output
    @render_widget
    def age_chart():
        """Population by age group"""
        df = filtered_data()
        
        if df.empty or 'Age' not in df.columns:
            return create_empty_chart("No age data available")
        
        age_df = df[(df['Age'].notna()) & (df['Age'] != 'Total')]
        if age_df.empty:
            age_df = df[df['Age'].notna()]
        
        if age_df.empty:
            return create_empty_chart("No age data for selected filters")
        
        age_data = age_df.groupby('Age')['Population'].sum().reset_index()
        age_order = ['Under 5 years', '5 to 9 years', '10 to 14 years', '15 to 17 years',
                    '18 and 19 years', '20 to 24 years', '25 to 29 years', '30 to 34 years',
                    '35 to 39 years', '40 to 44 years', '45 to 49 years', '50 to 54 years',
                    '55 to 59 years', '60 to 64 years', '65 to 69 years', '70 to 74 years',
                    '75 to 79 years', '80 to 84 years', '85 and over', 'Total']
        age_data['Age_Order'] = age_data['Age'].apply(lambda x: age_order.index(x) if x in age_order else 999)
        age_data = age_data.sort_values('Age_Order')
        
        fig = px.bar(age_data, x='Age', y='Population', title='Population by Age Group',
                    labels={'Population': 'Total Population', 'Age': 'Age Group'},
                    color_discrete_sequence=[COLORS['primary']])
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', xaxis_tickangle=-45, height=400)
        return fig
    
    @output
    @render_widget
    def zip_chart():
        """Population by ZIP code - for dashboard"""
        df = filtered_data()
        
        if df.empty or 'ZIP' not in df.columns:
            return create_empty_chart("No ZIP code data available")
        
        # Filter for valid ZIP codes
        zip_df = df[df['ZIP'].notna()].copy()
        zip_df['ZIP'] = zip_df['ZIP'].astype(str)
        valid_zips = zip_df[zip_df['ZIP'].str.len() == 5]
        
        if valid_zips.empty:
            return create_empty_chart("No valid ZIP code data for selected filters")
        
        zip_data = valid_zips.groupby('ZIP')['Population'].sum().reset_index().sort_values('Population', ascending=False)
        
        # Show top 15 for dashboard view
        zip_data = zip_data.head(15)
        
        fig = px.bar(zip_data, x='ZIP', y='Population', title='Top ZIP Codes by Population',
                    labels={'Population': 'Total Population', 'ZIP': 'ZIP Code'},
                    color_discrete_sequence=[COLORS['tertiary']])
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', xaxis_tickangle=-45, height=400)
        return fig
    
    @output
    @render_widget
    def zip_chart_detail():
        """Population by ZIP code - detailed view"""
        df = filtered_data()
        
        if df.empty or 'ZIP' not in df.columns:
            return create_empty_chart("No ZIP code data available")
        
        zip_df = df[df['ZIP'].notna()].copy()
        zip_df['ZIP'] = zip_df['ZIP'].astype(str)
        valid_zips = zip_df[zip_df['ZIP'].str.len() == 5]
        
        if valid_zips.empty:
            return create_empty_chart("No valid ZIP code data for selected filters")
        
        zip_data = valid_zips.groupby('ZIP')['Population'].sum().reset_index().sort_values('Population', ascending=False)
        
        fig = px.bar(zip_data, x='ZIP', y='Population', title='Population by ZIP Code',
                    labels={'Population': 'Total Population', 'ZIP': 'ZIP Code'},
                    color_discrete_sequence=[COLORS['tertiary']])
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', xaxis_tickangle=-45, height=500)
        return fig
    
    @output
    @render_widget
    def zip_comparison():
        """ZIP code comparison"""
        df = filtered_data()
        
        if df.empty or 'ZIP' not in df.columns:
            return create_empty_chart("No ZIP code data available")
        
        zip_df = df[df['ZIP'].notna()].copy()
        zip_df['ZIP'] = zip_df['ZIP'].astype(str)
        valid_zips = zip_df[zip_df['ZIP'].str.len() == 5]
        
        if valid_zips.empty:
            return create_empty_chart("No valid ZIP code data for selected filters")
        
        zip_data = valid_zips.groupby('ZIP')['Population'].sum().reset_index()
        top_zips = zip_data.nlargest(10, 'Population')
        
        fig = px.bar(top_zips, x='Population', y='ZIP', orientation='h',
                    title='Top 10 ZIP Codes by Population',
                    labels={'Population': 'Total Population', 'ZIP': 'ZIP Code'},
                    color_discrete_sequence=[COLORS['quaternary']])
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', height=500)
        return fig
    
    @output
    @render_widget
    def age_distribution():
        """Age distribution"""
        df = filtered_data()
        
        if df.empty or 'Age' not in df.columns:
            return create_empty_chart("No age data available")
        
        age_data = df.groupby('Age')['Population'].sum().reset_index()
        age_data = age_data[age_data['Age'] != 'Total']
        
        if age_data.empty:
            return create_empty_chart("No age data for selected filters")
        
        fig = px.histogram(age_data, x='Age', y='Population', title='Age Distribution',
                          labels={'Population': 'Total Population', 'Age': 'Age Group'},
                          color_discrete_sequence=[COLORS['quinary']])
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', xaxis_tickangle=-45, height=400)
        return fig
    
    @output
    @render_widget
    def gender_distribution():
        """Gender distribution"""
        df = filtered_data()
        
        if df.empty or 'Gender' not in df.columns:
            return create_empty_chart("No gender data available")
        
        gender_df = df[df['Gender'].notna()]
        if gender_df.empty:
            return create_empty_chart("No gender data for selected filters")
        
        gender_data = gender_df.groupby('Gender')['Population'].sum().reset_index()
        
        fig = px.bar(gender_data, x='Gender', y='Population', title='Gender Distribution',
                    labels={'Population': 'Total Population', 'Gender': 'Gender'},
                    color='Gender', color_discrete_sequence=[COLORS['primary'], COLORS['secondary']])
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', showlegend=False, height=400)
        return fig
    
    @output
    @render_widget
    def race_distribution():
        """Race/ethnicity distribution"""
        df = filtered_data()
        
        if df.empty or 'Race/Ethnicity' not in df.columns:
            return create_empty_chart("No race/ethnicity data available")
        
        race_df = df[df['Race/Ethnicity'].notna()]
        if race_df.empty:
            return create_empty_chart("No race/ethnicity data for selected filters")
        
        race_data = race_df.groupby('Race/Ethnicity')['Population'].sum().reset_index()
        
        fig = px.pie(race_data, values='Population', names='Race/Ethnicity',
                    title='Race/Ethnicity Distribution',
                    color='Race/Ethnicity', color_discrete_map=RACE_COLORS)
        fig.update_traces(textposition='inside', textinfo='percent+label')
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', height=500)
        return fig
    
    @output
    @render.table
    def data_table():
        """Display filtered data table"""
        df = filtered_data()
        
        if df.empty:
            return pd.DataFrame({"Message": ["No data available for selected filters"]})
        
        cols = []
        for col in ['Year', 'ZIP', 'Gender', 'Race/Ethnicity', 'Age', 'Population']:
            if col in df.columns:
                cols.append(col)
        
        display_df = df[cols].copy()
        
        if 'Population' in display_df.columns:
            display_df['Population'] = display_df['Population'].apply(lambda x: f"{x:,.0f}" if pd.notna(x) else "")
        
        return display_df.head(1000)
    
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


