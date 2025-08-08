import os
import pandas as pd
import numpy as np

# Configuration parameters
source_folder = 'your/source/folder/path'  # Replace with your folder containing CSV files
output_folder = 'your/output/folder/path'  # Replace with your desired output folder path
required_columns = [
    "TIMESTAMP_START", 'TA_F', 'TA_F_QC', 'VPD_F', 'VPD_F_QC', 'USTAR', 'USTAR_QC',
    'PA_F', 'PA_F_QC', 'WS_F', 'WS_F_QC', 'RH', 'NETRAD', 'NETRAD_QC', "G_F_MDS", "G_F_MDS_QC",
    'LE_F_MDS', 'LE_F_MDS_QC', 'H_F_MDS', 'H_F_MDS_QC'
]
fill_value = -9999

# Create output directory if it doesn't exist
os.makedirs(output_folder, exist_ok=True)

# Process each CSV file in source folder
for filename in os.listdir(source_folder):
    if filename.endswith('.csv'):
        file_path = os.path.join(source_folder, filename)
        
        try:
            # Read the CSV file
            df = pd.read_csv(file_path)
            
            # Add any missing required columns and fill them with default value
            for col in required_columns:
                if col not in df.columns:
                    df[col] = fill_value
            
            # Keep only the required columns
            df = df[required_columns]
            
            # Save the processed DataFrame to output folder
            output_path = os.path.join(output_folder, filename)
            df.to_csv(output_path, index=False)
            print(f"Successfully processed: {filename}")
            
        except Exception as e:
            print(f"Failed to process: {filename} - {str(e)}")

print("All files processed!")
