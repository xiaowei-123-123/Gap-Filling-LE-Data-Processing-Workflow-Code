import os
import pandas as pd
import numpy as np

# Configuration parameters
source_folder = 'your/source/folder/path'  # Replace with the folder containing your CSV files
output_folder = 'your/output/folder/path'  # Replace with your desired output folder path
required_columns = [
    "TIMESTAMP_START", 'TA_F', 'TA_F_QC', 'VPD_F', 'VPD_F_QC', 'USTAR', 'USTAR_QC',
    'PA_F', 'PA_F_QC', 'WS_F', 'WS_F_QC', 'RH', 'NETRAD', 'NETRAD_QC', "G_F_MDS", "G_F_MDS_QC",
    'LE_F_MDS', 'LE_F_MDS_QC', 'H_F_MDS', 'H_F_MDS_QC'
]
fill_value = -9999

# Create the output folder if it doesn't exist
os.makedirs(output_folder, exist_ok=True)

# Define mapping of data columns to their QC columns for cleaning
qc_mapping = {
    'TA_F': 'TA_F_QC',
    'VPD_F': 'VPD_F_QC',
    'USTAR': 'USTAR_QC',
    'PA_F': 'PA_F_QC',
    'WS_F': 'WS_F_QC',
    'NETRAD': 'NETRAD_QC',
    'G_F_MDS': 'G_F_MDS_QC',
    'LE_F_MDS': 'LE_F_MDS_QC',
    'H_F_MDS': 'H_F_MDS_QC'
}

# Process each CSV file in the source folder
for filename in os.listdir(source_folder):
    if filename.endswith('.csv'):
        file_path = os.path.join(source_folder, filename)
        output_path = os.path.join(output_folder, filename)
        
        try:
            # Read the CSV file
            df = pd.read_csv(file_path)
            
            # Add missing required columns and fill with default values
            for col in required_columns:
                if col not in df.columns:
                    df[col] = fill_value
            
            # Keep only the required columns
            df = df[required_columns]
            
            # Clean data based on QC columns
            for data_col, qc_col in qc_mapping.items():
                if qc_col in df.columns and data_col in df.columns:
                    # Identify rows where QC value is not zero (invalid data)
                    invalid_mask = df[qc_col] != 0
                    # Set invalid data values to fill_value
                    df.loc[invalid_mask, data_col] = fill_value
            
            # Save the cleaned dataframe to output folder
            df.to_csv(output_path, index=False)
            print(f"Successfully processed: {filename} -> Cleaned {sum(invalid_mask)} rows of {data_col}")
            
        except Exception as e:
            print(f"Failed to process: {filename} - {str(e)}")

print("All files cleaned successfully!")
