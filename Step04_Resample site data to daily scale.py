import os
import pandas as pd
import numpy as np
from pathlib import Path

def process_csv_files(input_folder, output_folder):
    # Ensure the output folder exists
    Path(output_folder).mkdir(parents=True, exist_ok=True)
    
    # Iterate through all CSV files in the input folder
    for filename in os.listdir(input_folder):
        if filename.endswith('.csv'):
            input_path = os.path.join(input_folder, filename)
            output_path = os.path.join(output_folder, filename)
            
            # Read the CSV file
            df = pd.read_csv(input_path)
            
            # Check if 'TIMESTAMP_START' column exists
            if 'TIMESTAMP_START' not in df.columns:
                print(f"Skipping file {filename}: 'TIMESTAMP_START' column not found.")
                continue
                
            # Drop all columns containing '_QC' case-insensitively
            qc_columns = [col for col in df.columns if '_QC' in col.upper()]
            df = df.drop(columns=qc_columns)
            
            # Convert 'TIMESTAMP_START' to datetime
            df['TIMESTAMP'] = pd.to_datetime(
                df['TIMESTAMP_START'].astype(str),
                format='%Y%m%d%H%M',
                errors='coerce'
            )
            
            # Filter out rows with invalid timestamps
            if df['TIMESTAMP'].isnull().any():
                print(f"Warning: File {filename} contains invalid timestamps; those rows have been dropped.")
                df = df.dropna(subset=['TIMESTAMP'])
            
            # Create a date column for grouping
            df['DATE'] = df['TIMESTAMP'].dt.date
            
            # Prepare a dataframe to store daily aggregated results
            result_df = pd.DataFrame()
            result_df['DATE'] = sorted(df['DATE'].unique())
            
            # Process numeric columns, excluding time-related columns
            numeric_cols = df.select_dtypes(include=np.number).columns.tolist()
            for col in numeric_cols:
                if col in ['TIMESTAMP_START', 'TIMESTAMP']:
                    continue
                
                daily_means = []
                # Group by 'DATE' to calculate daily means, skipping days with -9999 in data
                for date, group in df.groupby('DATE'):
                    if (group[col] == -9999).any():
                        daily_means.append(-9999)
                    else:
                        daily_means.append(group[col].mean())
                
                result_df[col] = daily_means
            
            # Add 'TIMESTAMP_START' column formatted as YYYYMMDD string
            result_df['TIMESTAMP_START'] = pd.to_datetime(result_df['DATE']).dt.strftime('%Y%m%d')
            
            # Reorder columns to place 'TIMESTAMP_START' first
            columns = ['TIMESTAMP_START'] + [col for col in result_df.columns if col not in ['TIMESTAMP_START', 'DATE']]
            result_df = result_df[columns]
            
            # Save the processed DataFrame to the output folder
            result_df.to_csv(output_path, index=False)
            print(f"Processed successfully: {filename} -> {output_path}")


if __name__ == "__main__":
    input_folder = 'your/input/folder/path'    # Replace with your input folder path
    output_folder = 'your/output/folder/path'  # Replace with your output folder path
    
    process_csv_files(input_folder, output_folder)
    print("All files processed!")
