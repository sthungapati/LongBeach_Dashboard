# Long Beach Demographic Dashboard

An interactive data visualization and reporting tool for the Long Beach Department of Health and Human Services. This dashboard provides comprehensive demographic profiles of Long Beach, including population estimates disaggregated by age, gender, race/ethnicity, and ZIP code.

## Features

- **Interactive Filters**: Filter data by year, ZIP code, gender, race/ethnicity, and age group
- **Multiple Visualizations**: 
  - Population trends over time
  - Demographic breakdowns by race, gender, and age
  - ZIP code analysis and comparisons
  - Age and gender distributions
- **Export Functionality**: Download filtered data as CSV
- **Colorblind-Friendly**: Uses accessible color palettes for all visualizations
- **Responsive Design**: Modern, user-friendly interface

## Installation

1. Ensure Python 3.8+ is installed
2. Install required packages:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Place all Excel data files in the same directory as `app.py`
2. Run the dashboard using one of these methods:
   
   **Windows:**
   ```bash
   run_dashboard.bat
   ```
   
   **Mac/Linux:**
   ```bash
   chmod +x run_dashboard.sh
   ./run_dashboard.sh
   ```
   
   **Or directly with Python:**
   ```bash
   shiny run app.py
   ```
   
3. The dashboard will automatically open in your default web browser
4. If it doesn't open automatically, navigate to the URL shown in the terminal (typically `http://127.0.0.1:8000`)
5. Use the filters in the sidebar to explore different demographic views
6. Click on different tabs to see various visualizations
7. Use the "Download Filtered Data" button to export data as CSV

## Data Files

The dashboard expects the following Excel files:
- `ZIP &Year.xlsx` - Main comprehensive data file
- `Long Beach Population.xlsx` - Population data
- `Long Beach Race & Ethnicity.xlsx` - Race and ethnicity data
- Other supporting Excel files as needed

## Dashboard Tabs

1. **Overview**: High-level population trends and demographic breakdowns
2. **ZIP Code Analysis**: Detailed ZIP code population analysis and comparisons
3. **Demographics**: Age, gender, and race/ethnicity distributions
4. **Data Table**: View and export filtered data

## Technology Stack

- **Shiny for Python**: Web framework for interactive dashboards
- **Plotly**: Interactive visualizations
- **Pandas**: Data processing and manipulation
- **OpenPyXL**: Excel file reading

## Project Structure

```
.
├── app.py                 # Main Shiny dashboard application
├── data_processor.py      # Data loading and processing module
├── data_loader.py         # Alternative data loader (legacy)
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── [Excel data files]    # Source data files
```

## Notes

- The dashboard automatically loads and processes data on startup
- Data is filtered in real-time based on user selections
- All visualizations are interactive and can be zoomed/panned
- Export functionality downloads the currently filtered dataset

## Support

For technical questions or issues, please contact the project team.

