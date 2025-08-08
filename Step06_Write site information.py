import os
import pandas as pd
from pathlib import Path

# Configuration paths
input_dir = Path("your/input/folder/path")      # Folder containing original CSV files
excel_path = Path("your/excel/file/path.xlsx")  # Excel file with site metadata
output_dir = Path("your/output/folder/path")    # Output folder for processed CSV files

# Step 1: Extract site name from CSV filename
def extract_site_name(filename):
    """
    Extract site name from CSV filename (assumes the site name is the second element
    after splitting by underscore)
    """
    parts = filename.stem.split('_')
    if len(parts) >= 3:
        return parts[1]
    raise ValueError(f"Filename format invalid: {filename}")

# Step 2: Load site metadata from Excel
def load_excel_data(excel_path):
    """
    Load site metadata from Excel into a dictionary keyed by site name
    """
    df_excel = pd.read_excel(excel_path)
    site_data = {}
    for _, row in df_excel.iterrows():
        site = row['Site']
        site_data[site] = {
            'Longitude': row['Longitude(°)'],
            'Latitude': row['Latitude(°)'],
            'IGBP': row['IGBP']
        }
    return site_data

# Step 3: Process a single CSV file
def process_csv_file(csv_file, site_data, output_dir):
    """
    Inserts longitude, latitude, and IGBP columns into the CSV based on site name
    and saves the result to the output directory using site name as filename
    """
    try:
        # Extract site name from filename
        site_name = extract_site_name(csv_file)
        
        if site_name not in site_data:
            print(f"Warning: Site '{site_name}' not found in Excel data, skipping {csv_file.name}")
            return
        
        # Read CSV data
        df_csv = pd.read_csv(csv_file)
        
        # Retrieve site info
        lon = site_data[site_name]['Longitude']
        lat = site_data[site_name]['Latitude']
        igbp = site_data[site_name]['IGBP']
        
        # Insert columns at specified positions
        df_csv.insert(1, 'Longitude', lon)
        df_csv.insert(2, 'Latitude', lat)
        df_csv.insert(3, 'IGBP', igbp)
        
        # Save processed CSV file
        output_path = output_dir / f"{site_name}.csv"
        df_csv.to_csv(output_path, index=False)
        print(f"Successfully processed: {csv_file.name} -> saved as {output_path.name}")
        
    except Exception as e:
        print(f"Error processing file {csv_file.name}: {e}")

# Main script
if __name__ == "__main__":
    # Ensure output directory exists
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Load site metadata from Excel
    try:
        site_data = load_excel_data(excel_path)
        print(f"Loaded Excel data with {len(site_data)} sites")
    except Exception as e:
        print(f"Failed to load Excel data: {e}")
        exit(1)
    
    # List all CSV files in input directory
    csv_files = list(input_dir.glob('*.csv'))
    if not csv_files:
        print(f"No CSV files found in {input_dir}")
        exit(1)
    
    print(f"Found {len(csv_files)} CSV files, starting processing...")
    
    # Process each CSV file
    for csv_file in csv_files:
        process_csv_file(csv_file, site_data, output_dir)
    
    print("\nProcessing complete! All results saved to:", output_dir)
