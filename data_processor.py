"""
Simplified data processor for Long Beach demographic data
Processes Excel files and creates clean dataframes for the dashboard
"""
import pandas as pd
import numpy as np
import os

def load_and_process_data():
    """Load all Excel files and create clean dataframes"""
    data = {}
    
    # Process ZIP & Year file - main comprehensive file
    zip_file = "ZIP &Year.xlsx"
    if os.path.exists(zip_file):
        print("Processing ZIP & Year file...")
        
        # Load Race by Year
        try:
            df_race = pd.read_excel(zip_file, sheet_name="RACE BY YEAR")
            race_data = process_race_by_year(df_race)
            if not race_data.empty:
                data['race_by_year'] = race_data
                print(f"  - Race by Year: {len(race_data)} records")
            else:
                print(f"  - Race by Year: No data extracted")
        except Exception as e:
            print(f"  - Error loading Race by Year: {e}")
            import traceback
            traceback.print_exc()
        
        # Load Gender and Total by Year
        try:
            df_gen = pd.read_excel(zip_file, sheet_name="GEN AND TOTAL BY YEAR")
            gen_data = process_gender_total(df_gen)
            if not gen_data.empty:
                data['gender_total'] = gen_data
                print(f"  - Gender & Total: {len(gen_data)} records")
        except Exception as e:
            print(f"  - Error loading Gender & Total: {e}")
        
        # Load Census Tract
        try:
            df_ct = pd.read_excel(zip_file, sheet_name="CT 2021")
            if not df_ct.empty:
                data['census_tract'] = df_ct
                print(f"  - Census Tract: {len(df_ct)} records")
        except Exception as e:
            print(f"  - Error loading Census Tract: {e}")
        
        # Load Zip, Gender, Age by Year
        try:
            df_zip = pd.read_excel(zip_file, sheet_name="Zip, Gender, Age by Year", header=None)
            zip_data = process_zip_gender_age(df_zip)
            if not zip_data.empty:
                data['zip_gender_age'] = zip_data
                print(f"  - ZIP, Gender, Age: {len(zip_data)} records")
        except Exception as e:
            print(f"  - Error loading ZIP, Gender, Age: {e}")
    
    # Process other files
    if os.path.exists("Long Beach Population.xlsx"):
        try:
            xls = pd.ExcelFile("Long Beach Population.xlsx")
            for sheet in xls.sheet_names:
                df = pd.read_excel("Long Beach Population.xlsx", sheet_name=sheet)
                data[f'population_{sheet.lower().replace(" ", "_")}'] = df
        except Exception as e:
            print(f"Error loading Long Beach Population: {e}")
    
    if os.path.exists("Long Beach Race & Ethnicity.xlsx"):
        try:
            xls = pd.ExcelFile("Long Beach Race & Ethnicity.xlsx")
            for sheet in xls.sheet_names:
                df = pd.read_excel("Long Beach Race & Ethnicity.xlsx", sheet_name=sheet)
                data[f'race_ethnicity_{sheet.lower().replace(" ", "_")}'] = df
        except Exception as e:
            print(f"Error loading Long Beach Race & Ethnicity: {e}")
    
    return data

def process_race_by_year(df):
    """Process RACE BY YEAR sheet"""
    records = []
    
    # Find year columns (first row should have years)
    first_row = df.iloc[0]
    year_cols = {}
    for i, col in enumerate(df.columns[1:], 1):
        val = first_row.iloc[i] if i < len(first_row) else None
        if pd.notna(val) and isinstance(val, (int, float)) and 2010 <= val <= 2030:
            year_cols[i] = int(val)
    
    current_race = None
    
    for idx, row in df.iterrows():
        first_val = row.iloc[0]
        
        if pd.isna(first_val):
            continue
        
        first_str = str(first_val).strip().upper()
        
        # Check for race category
        if "HISPANIC" in first_str or "LATINO" in first_str:
            current_race = "Hispanic/Latino"
        elif "WHITE" in first_str and "NON" not in first_str:
            current_race = "White"
        elif "ASIAN" in first_str:
            current_race = "Asian"
        elif "BLACK" in first_str or "AFRICAN" in first_str:
            current_race = "Black/African American"
        elif "MULTIRACIAL" in first_str or "MULTI" in first_str:
            current_race = "Multiracial"
        else:
            # Check if it's a data row
            if current_race and any(term in str(first_val) for term in 
                                   ["Total", "Male", "Female", "Under", "to", "years", "and", "over"]):
                category = str(first_val).strip()
                
                # Extract gender
                gender = None
                if "Male" in category:
                    gender = "Male"
                elif "Female" in category:
                    gender = "Female"
                
                # Extract age
                age = None
                if "Total" in category:
                    age = "Total"
                elif "Under 5" in category:
                    age = "Under 5 years"
                elif "5 to 9" in category:
                    age = "5 to 9 years"
                elif "10 to 14" in category:
                    age = "10 to 14 years"
                elif "15 to 17" in category:
                    age = "15 to 17 years"
                elif "18 and 19" in category:
                    age = "18 and 19 years"
                elif "20 to 24" in category:
                    age = "20 to 24 years"
                elif "25 to 29" in category:
                    age = "25 to 29 years"
                elif "30 to 34" in category:
                    age = "30 to 34 years"
                elif "35 to 39" in category:
                    age = "35 to 39 years"
                elif "40 to 44" in category:
                    age = "40 to 44 years"
                elif "45 to 49" in category:
                    age = "45 to 49 years"
                elif "50 to 54" in category:
                    age = "50 to 54 years"
                elif "55 to 59" in category:
                    age = "55 to 59 years"
                elif "60 to 64" in category:
                    age = "60 to 64 years"
                elif "65 to 69" in category:
                    age = "65 to 69 years"
                elif "70 to 74" in category:
                    age = "70 to 74 years"
                elif "75 to 79" in category:
                    age = "75 to 79 years"
                elif "80 to 84" in category:
                    age = "80 to 84 years"
                elif "85 and over" in category or "85+" in category:
                    age = "85 and over"
                
                # Get values for each year
                for col_idx, year in year_cols.items():
                    if col_idx < len(row):
                        val = row.iloc[col_idx]
                        if pd.notna(val) and isinstance(val, (int, float)) and val > 0:
                            records.append({
                                'Race/Ethnicity': current_race,
                                'Year': year,
                                'Gender': gender,
                                'Age': age,
                                'Population': float(val)
                            })
    
    return pd.DataFrame(records)

def process_gender_total(df):
    """Process GEN AND TOTAL BY YEAR sheet"""
    records = []
    
    # Find years
    first_row = df.iloc[0]
    year_cols = {}
    for i, col in enumerate(df.columns[1:], 1):
        val = first_row.iloc[i] if i < len(first_row) else None
        if pd.notna(val) and isinstance(val, (int, float)) and 2010 <= val <= 2030:
            year_cols[i] = int(val)
    
    for idx, row in df.iterrows():
        category = str(row.iloc[0]) if pd.notna(row.iloc[0]) else ""
        
        if any(term in category for term in ["Total", "Male", "Female", "Under", "to", "years", "and", "over"]):
            # Extract gender
            gender = None
            if "Male" in category:
                gender = "Male"
            elif "Female" in category:
                gender = "Female"
            
            # Extract age
            age = None
            if "Total" in category and gender is None:
                age = "Total"
            elif "Under 5" in category:
                age = "Under 5 years"
            elif "5 to 9" in category:
                age = "5 to 9 years"
            elif "10 to 14" in category:
                age = "10 to 14 years"
            elif "15 to 17" in category:
                age = "15 to 17 years"
            elif "18 and 19" in category:
                age = "18 and 19 years"
            elif "20 to 24" in category:
                age = "20 to 24 years"
            elif "25 to 29" in category:
                age = "25 to 29 years"
            elif "30 to 34" in category:
                age = "30 to 34 years"
            elif "35 to 39" in category:
                age = "35 to 39 years"
            elif "40 to 44" in category:
                age = "40 to 44 years"
            elif "45 to 49" in category:
                age = "45 to 49 years"
            elif "50 to 54" in category:
                age = "50 to 54 years"
            elif "55 to 59" in category:
                age = "55 to 59 years"
            elif "60 to 64" in category:
                age = "60 to 64 years"
            elif "65 to 69" in category:
                age = "65 to 69 years"
            elif "70 to 74" in category:
                age = "70 to 74 years"
            elif "75 to 79" in category:
                age = "75 to 79 years"
            elif "80 to 84" in category:
                age = "80 to 84 years"
            elif "85 and over" in category or "85+" in category:
                age = "85 and over"
            
            for col_idx, year in year_cols.items():
                if col_idx < len(row):
                    val = row.iloc[col_idx]
                    if pd.notna(val) and isinstance(val, (int, float)) and val > 0:
                        records.append({
                            'Year': year,
                            'Gender': gender,
                            'Age': age,
                            'Population': float(val)
                        })
    
    return pd.DataFrame(records)

def process_zip_gender_age(df):
    """Process Zip, Gender, Age by Year sheet"""
    records = []
    current_zip = None
    current_gender = None
    current_year = None
    
    # Process the sheet which has a complex structure
    # Format: Year header, then ZIP codes in columns, then Gender, then Age rows
    
    for idx, row in df.iterrows():
        row_vals = row.values
        
        # Check for year header (row 0 or 1 typically)
        if idx <= 2 and pd.notna(row_vals[0]):
            year_str = str(row_vals[0]).strip()
            if "Year" in year_str:
                year_str = year_str.replace("Year", "").strip()
                try:
                    current_year = int(year_str)
                except:
                    pass
        
        # Check for ZIP code in any column (5 digits)
        for col_idx in range(len(row_vals)):
            if pd.notna(row_vals[col_idx]):
                val_str = str(row_vals[col_idx]).strip()
                # Check if it's a 5-digit ZIP code
                if val_str.isdigit() and len(val_str) == 5:
                    current_zip = val_str
                # Check if it's a gender
                elif val_str in ["Male", "Female"]:
                    current_gender = val_str
        
        # Check for age category in first column
        if pd.notna(row_vals[0]):
            age_str = str(row_vals[0]).strip()
            if any(term in age_str for term in ["Under 5", "5 to 9", "10 to 14", "15 to 17", 
                                               "18 and 19", "20 to 24", "25 to 29", "30 to 34",
                                               "35 to 39", "40 to 44", "45 to 49", "50 to 54",
                                               "55 to 59", "60 to 64", "65 to 69", "70 to 74",
                                               "75 to 79", "80 to 84", "85 and over", "Total"]):
                age = age_str
                
                # Get population value from column 1 (after ZIP/Gender column)
                if len(row_vals) > 1 and pd.notna(row_vals[1]):
                    try:
                        pop = float(row_vals[1])
                        if pop > 0:
                            # Try to use current context
                            if current_zip and current_year and current_gender:
                                records.append({
                                    'ZIP': current_zip,
                                    'Year': current_year,
                                    'Gender': current_gender,
                                    'Age': age,
                                    'Population': pop
                                })
                    except:
                        pass
    
    return pd.DataFrame(records)

def get_combined_data(data_dict):
    """Combine all data into a single dataframe"""
    combined = []
    
    # Add race by year data
    if 'race_by_year' in data_dict and not data_dict['race_by_year'].empty:
        df = data_dict['race_by_year'].copy()
        combined.append(df)
    
    # Add gender total data
    if 'gender_total' in data_dict and not data_dict['gender_total'].empty:
        df = data_dict['gender_total'].copy()
        combined.append(df)
    
    # Add ZIP gender age data
    if 'zip_gender_age' in data_dict and not data_dict['zip_gender_age'].empty:
        df = data_dict['zip_gender_age'].copy()
        combined.append(df)
    
    if combined:
        result = pd.concat(combined, ignore_index=True, sort=False)
        # Clean data
        result = result.dropna(subset=['Population'])
        result['Population'] = pd.to_numeric(result['Population'], errors='coerce')
        result = result[result['Population'] > 0]
        
        # Standardize years
        if 'Year' in result.columns:
            result['Year'] = pd.to_numeric(result['Year'], errors='coerce')
            result = result.dropna(subset=['Year'])
            result['Year'] = result['Year'].astype(int)
        
        return result
    else:
        return pd.DataFrame()

