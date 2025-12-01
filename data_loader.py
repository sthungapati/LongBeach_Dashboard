"""
Data loading and cleaning module for Long Beach demographic dashboard
"""
import pandas as pd
import numpy as np
import os
from typing import Dict, List, Optional

class LongBeachDataLoader:
    """Load and clean Long Beach demographic data from Excel files"""
    
    def __init__(self, data_dir: str = "."):
        self.data_dir = data_dir
        self.data = {}
        
    def load_all_data(self):
        """Load and process all Excel files"""
        print("Loading Long Beach demographic data...")
        
        # Load main ZIP & Year file (most comprehensive)
        zip_file = "ZIP &Year.xlsx"
        if os.path.exists(zip_file):
            self._load_zip_year_data(zip_file)
            self._load_race_by_year(zip_file)
            self._load_gender_total_by_year(zip_file)
            self._load_zip_gender_age_by_year(zip_file)
            self._load_census_tract_data(zip_file)
        
        # Load other files
        if os.path.exists("Long Beach Population.xlsx"):
            self._load_population_data("Long Beach Population.xlsx")
        
        if os.path.exists("Long Beach Race & Ethnicity.xlsx"):
            self._load_race_ethnicity_data("Long Beach Race & Ethnicity.xlsx")
        
        print(f"Loaded {len(self.data)} datasets")
        return self.data
    
    def _load_zip_year_data(self, filepath: str):
        """Load ZIP code and year data"""
        try:
            # Load the "Zip and Year" sheet
            df = pd.read_excel(filepath, sheet_name="Zip and Year", header=None)
            
            # Find where actual data starts
            data_rows = []
            current_zip = None
            current_year = None
            current_gender = None
            
            for idx, row in df.iterrows():
                row_values = row.values
                
                # Check for year header
                if pd.notna(row_values[0]) and "Year" in str(row_values[0]):
                    current_year = str(row_values[0]).replace("Year", "").strip()
                    continue
                
                # Check for ZIP code
                if pd.notna(row_values[1]) and str(row_values[1]).isdigit() and len(str(row_values[1])) == 5:
                    current_zip = str(int(row_values[1]))
                    continue
                
                # Check for gender
                if pd.notna(row_values[1]) and str(row_values[1]).strip() in ["Male", "Female"]:
                    current_gender = str(row_values[1]).strip()
                    continue
                
                # Check for age category
                if pd.notna(row_values[0]) and any(age_term in str(row_values[0]) for age_term in 
                                                   ["Under 5", "5 to 9", "10 to 14", "15 to 17", "18 and 19", 
                                                    "20 to 24", "25 to 29", "30 to 34", "35 to 39", "40 to 44",
                                                    "45 to 49", "50 to 54", "55 to 59", "60 to 64", "65 to 69",
                                                    "70 to 74", "75 to 79", "80 to 84", "85 and over", "Total"]):
                    age = str(row_values[0]).strip()
                    
                    # Extract population values for each year column
                    for col_idx in range(2, len(row_values)):
                        if pd.notna(row_values[col_idx]):
                            try:
                                pop = float(row_values[col_idx])
                                if pop > 0:
                                    data_rows.append({
                                        'ZIP': current_zip,
                                        'Year': current_year,
                                        'Gender': current_gender,
                                        'Age': age,
                                        'Population': pop
                                    })
                            except:
                                pass
            
            if data_rows:
                self.data['zip_year'] = pd.DataFrame(data_rows)
                print(f"Loaded ZIP & Year data: {len(data_rows)} records")
        except Exception as e:
            print(f"Error loading ZIP & Year data: {e}")
    
    def _load_race_by_year(self, filepath: str):
        """Load race/ethnicity data by year"""
        try:
            df = pd.read_excel(filepath, sheet_name="RACE BY YEAR")
            
            # The structure has race categories in first column, years as headers
            race_data = []
            current_race = None
            
            # Find year columns (numeric values in first row)
            year_row = df.iloc[0]
            years = []
            for col in df.columns[1:]:
                val = year_row[col]
                if pd.notna(val) and isinstance(val, (int, float)) and 2010 <= val <= 2030:
                    years.append(int(val))
            
            # Process each row
            for idx, row in df.iterrows():
                first_col = str(row.iloc[0]) if pd.notna(row.iloc[0]) else ""
                
                # Check if this is a race category header
                if any(race in first_col.upper() for race in ["HISPANIC", "LATINO", "WHITE", "ASIAN", "BLACK", "MULTIRACIAL"]):
                    current_race = first_col.strip().replace(":", "").upper()
                    continue
                
                # Check if this is an age category or total
                if any(term in first_col for term in ["Total", "Male", "Female", "Under", "to", "years", "and"]):
                    age_gender = first_col.strip()
                    
                    # Extract values for each year
                    for i, year in enumerate(years):
                        col_idx = i + 1
                        if col_idx < len(row):
                            val = row.iloc[col_idx]
                            if pd.notna(val) and isinstance(val, (int, float)) and val > 0:
                                race_data.append({
                                    'Race/Ethnicity': current_race,
                                    'Year': year,
                                    'Age_Gender': age_gender,
                                    'Population': float(val)
                                })
            
            if race_data:
                self.data['race_by_year'] = pd.DataFrame(race_data)
                print(f"Loaded Race by Year data: {len(race_data)} records")
        except Exception as e:
            print(f"Error loading Race by Year data: {e}")
    
    def _load_gender_total_by_year(self, filepath: str):
        """Load gender and total population by year"""
        try:
            df = pd.read_excel(filepath, sheet_name="GEN AND TOTAL BY YEAR")
            
            gender_data = []
            
            # Find years from first row
            year_row = df.iloc[0]
            years = []
            for col in df.columns[1:]:
                val = year_row[col]
                if pd.notna(val) and isinstance(val, (int, float)) and 2010 <= val <= 2030:
                    years.append(int(val))
            
            # Process rows
            for idx, row in df.iterrows():
                category = str(row.iloc[0]) if pd.notna(row.iloc[0]) else ""
                
                if any(term in category for term in ["Total", "Male", "Female", "Under", "to", "years", "and"]):
                    for i, year in enumerate(years):
                        col_idx = i + 1
                        if col_idx < len(row):
                            val = row.iloc[col_idx]
                            if pd.notna(val) and isinstance(val, (int, float)) and val > 0:
                                gender_data.append({
                                    'Year': year,
                                    'Category': category.strip(),
                                    'Population': float(val)
                                })
            
            if gender_data:
                self.data['gender_total'] = pd.DataFrame(gender_data)
                print(f"Loaded Gender & Total by Year data: {len(gender_data)} records")
        except Exception as e:
            print(f"Error loading Gender & Total data: {e}")
    
    def _load_zip_gender_age_by_year(self, filepath: str):
        """Load ZIP, Gender, Age by Year data"""
        try:
            df = pd.read_excel(filepath, sheet_name="Zip, Gender, Age by Year", header=None)
            
            zip_data = []
            current_zip = None
            current_gender = None
            current_year = None
            
            for idx, row in df.iterrows():
                row_vals = row.values
                
                # Check for year
                if pd.notna(row_vals[0]) and "Year" in str(row_vals[0]):
                    current_year = str(row_vals[0]).replace("Year", "").strip()
                    continue
                
                # Check for ZIP
                if pd.notna(row_vals[1]) and str(row_vals[1]).isdigit() and len(str(row_vals[1])) == 5:
                    current_zip = str(int(row_vals[1]))
                    continue
                
                # Check for gender
                if pd.notna(row_vals[1]) and str(row_vals[1]).strip() in ["Male", "Female"]:
                    current_gender = str(row_vals[1]).strip()
                    continue
                
                # Check for age
                if pd.notna(row_vals[0]) and any(term in str(row_vals[0]) for term in 
                                                ["Under 5", "5 to 9", "10 to 14", "15 to 17", "18 and 19",
                                                 "20 to 24", "25 to 29", "30 to 34", "35 to 39", "40 to 44",
                                                 "45 to 49", "50 to 54", "55 to 59", "60 to 64", "65 to 69",
                                                 "70 to 74", "75 to 79", "80 to 84", "85 and over", "Total"]):
                    age = str(row_vals[0]).strip()
                    
                    # Check for population value
                    for col_idx in range(2, len(row_vals)):
                        if pd.notna(row_vals[col_idx]):
                            try:
                                pop = float(row_vals[col_idx])
                                if pop > 0:
                                    zip_data.append({
                                        'ZIP': current_zip,
                                        'Year': current_year,
                                        'Gender': current_gender,
                                        'Age': age,
                                        'Population': pop
                                    })
                            except:
                                pass
            
            if zip_data:
                self.data['zip_gender_age'] = pd.DataFrame(zip_data)
                print(f"Loaded ZIP, Gender, Age by Year data: {len(zip_data)} records")
        except Exception as e:
            print(f"Error loading ZIP, Gender, Age by Year: {e}")
    
    def _load_census_tract_data(self, filepath: str):
        """Load Census Tract data"""
        try:
            df = pd.read_excel(filepath, sheet_name="CT 2021")
            if 'Census Tract' in df.columns and 'Population' in df.columns:
                self.data['census_tract'] = df[['Census Tract', 'Population']].copy()
                self.data['census_tract']['Census Tract'] = self.data['census_tract']['Census Tract'].astype(str)
                print(f"Loaded Census Tract data: {len(df)} records")
        except Exception as e:
            print(f"Error loading Census Tract data: {e}")
    
    def _load_population_data(self, filepath: str):
        """Load general population data"""
        try:
            xls = pd.ExcelFile(filepath)
            for sheet_name in xls.sheet_names:
                df = pd.read_excel(filepath, sheet_name=sheet_name)
                self.data[f'population_{sheet_name.lower().replace(" ", "_")}'] = df
                print(f"Loaded population data from sheet: {sheet_name}")
        except Exception as e:
            print(f"Error loading population data: {e}")
    
    def _load_race_ethnicity_data(self, filepath: str):
        """Load race and ethnicity data"""
        try:
            xls = pd.ExcelFile(filepath)
            for sheet_name in xls.sheet_names:
                df = pd.read_excel(filepath, sheet_name=sheet_name)
                self.data[f'race_ethnicity_{sheet_name.lower().replace(" ", "_")}'] = df
                print(f"Loaded race/ethnicity data from sheet: {sheet_name}")
        except Exception as e:
            print(f"Error loading race/ethnicity data: {e}")
    
    def get_combined_dataframe(self) -> pd.DataFrame:
        """Create a combined, cleaned dataframe for dashboard use"""
        combined_data = []
        
        # Combine ZIP, Gender, Age data
        if 'zip_gender_age' in self.data and not self.data['zip_gender_age'].empty:
            df = self.data['zip_gender_age'].copy()
            df['Data_Source'] = 'ZIP_Gender_Age'
            combined_data.append(df)
        
        if 'zip_year' in self.data and not self.data['zip_year'].empty:
            df = self.data['zip_year'].copy()
            df['Data_Source'] = 'ZIP_Year'
            combined_data.append(df)
        
        # Add race data
        if 'race_by_year' in self.data and not self.data['race_by_year'].empty:
            df = self.data['race_by_year'].copy()
            # Try to extract gender and age from Age_Gender column
            if 'Age_Gender' in df.columns:
                df[['Gender', 'Age']] = df['Age_Gender'].str.split(':', expand=True)
                df['Gender'] = df['Gender'].str.strip()
                df['Age'] = df['Age'].str.strip()
            df['Data_Source'] = 'Race_By_Year'
            combined_data.append(df)
        
        if combined_data:
            result = pd.concat(combined_data, ignore_index=True)
            # Clean and standardize
            result = result.dropna(subset=['Population'])
            result['Population'] = pd.to_numeric(result['Population'], errors='coerce')
            result = result[result['Population'] > 0]
            
            # Standardize ZIP codes
            if 'ZIP' in result.columns:
                result['ZIP'] = result['ZIP'].astype(str).str.zfill(5)
            
            # Standardize years
            if 'Year' in result.columns:
                result['Year'] = pd.to_numeric(result['Year'], errors='coerce')
                result = result.dropna(subset=['Year'])
                result['Year'] = result['Year'].astype(int)
            
            return result
        else:
            return pd.DataFrame()
    
    def get_summary_stats(self) -> Dict:
        """Get summary statistics"""
        stats = {}
        
        if 'zip_gender_age' in self.data:
            df = self.data['zip_gender_age']
            stats['total_records'] = len(df)
            if 'Year' in df.columns:
                stats['years'] = sorted(df['Year'].dropna().unique().tolist())
            if 'ZIP' in df.columns:
                stats['zip_codes'] = sorted(df['ZIP'].dropna().unique().tolist())
            if 'Gender' in df.columns:
                stats['genders'] = df['Gender'].dropna().unique().tolist()
            if 'Population' in df.columns:
                stats['total_population'] = df['Population'].sum()
        
        return stats


