import os
import pandas as pd
import numpy as np

# Configuration parameters
source_folder = 'your/source/folder/path'  # Replace with the folder containing your CSV files
output_folder = 'your/output/folder/path'  # Replace with your desired output folder path

# Define columns and their valid ranges
value_ranges = {
    'TA_F': (-50, 50),        # Temperature range (°C)
    'VPD_F': (0, 50),         # Vapor pressure deficit range (hPa)
    'PA_F': (70, 110),        # Atmospheric pressure range (kPa)
    'WS_F': (0, 20),          # Wind speed range (m/s)
    'RH': (0, 100),           # Relative humidity range (%)
    'USTAR': (0, 2),          # Friction velocity range (m/s)
    'NETRAD': (-100, 700),    # Net radiation range (W/m²)
    'G_F_MDS': (-100, 200),   # Soil heat flux range (W/m²)
    'LE_F_MDS': (-100, 700),  # Latent heat flux range (W/m²)
    'H_F_MDS': (-100, 700)    # Sensible heat flux range (W/m²)
}

# Create output folder if it doesn't exist
os.makedirs(output_folder, exist_ok=True)

# Process each CSV file in source folder
for filename in os.listdir(source_folder):
    if filename.endswith('.csv'):
        file_path = os.path.join(source_folder, filename)
        output_path = os.path.join(output_folder, filename)
        
        try:
            # Read the CSV file
            df = pd.read_csv(file_path)
            
            # Record original counts of non-missing values for each relevant column
            original_counts = {}
            for col in value_ranges.keys():
                if col in df.columns:
                    original_counts[col] = df[col].count()
            
            # Clean data based on defined valid ranges
            for col, (min_val, max_val) in value_ranges.items():
                if col in df.columns:
                    # Create mask for values outside the valid range
                    out_of_range_mask = (df[col] < min_val) | (df[col] > max_val)
                    # Replace values out of range with fill value (-9999)
                    df.loc[out_of_range_mask, col] = -9999
                    
                    # Report the number of replacements
                    n_out = out_of_range_mask.sum()
                    if n_out > 0:
                        print(f"{filename}: Column '{col}' has {n_out} values out of range ({min_val} to {max_val})")
            
            # Save the cleaned DataFrame to output folder
            df.to_csv(output_path, index=False)
            print(f"Successfully processed: {filename} -> saved to {output_folder}")
            
            # Calculate and display the number and percentage of replaced values per column
            for col in value_ranges.keys():
                if col in df.columns:
                    n_after = df[col].count()  # number of non-missing values after replacement
                    n_replaced = original_counts[col] - n_after
                    if n_replaced > 0:
                        pct = (n_replaced / original_counts[col]) * 100
                        print(f"  {col}: Replaced {n_replaced} values ({pct:.2f}%)")
            
        except Exception as e:
            print(f"Failed to process: {filename} - {str(e)}")

print("All files range check and cleaning completed!")
