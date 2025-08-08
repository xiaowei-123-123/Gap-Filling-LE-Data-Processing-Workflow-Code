import pandas as pd
import numpy as np
import os
from pathlib import Path

def process_csv_folder(input_folder, output_folder=None):
    """
    Process all CSV files in a folder, removing data for any year that contains
    100 or more consecutive -9999 values in the 'LE_F_MDS' column.
    Saves cleaned files to an output folder.
    
    :param input_folder: Path to input folder containing CSV files
    :param output_folder: Path to output folder for saving processed files
                          (defaults to a "processed" folder within input_folder)
    """
    # Define input and output directories
    input_dir = Path(input_folder)
    if output_folder is None:
        output_dir = input_dir / "processed"
    else:
        output_dir = Path(output_folder)
    
    # Create output directory if it doesn't exist
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"Processed files will be saved to: {output_dir}")
    
    # Get all CSV files in input directory
    csv_files = list(input_dir.glob('*.csv'))
    
    if not csv_files:
        print(f"No CSV files found in {input_dir}")
        return
    
    # Process each CSV file
    for file in csv_files:
        output_path = output_dir / file.name
        print(f"\nProcessing file: {file.name}")
        
        try:
            # Read CSV file
            df = pd.read_csv(file)
            
            # Check for required columns
            if 'TIMESTAMP_START' not in df.columns or 'LE_F_MDS' not in df.columns:
                print("  Skipped: missing required column 'TIMESTAMP_START' or 'LE_F_MDS'")
                continue
            
            # Convert 'TIMESTAMP_START' to datetime and extract year
            df['DATE'] = pd.to_datetime(df['TIMESTAMP_START'].astype(str), format='%Y%m%d', errors='coerce')
            df['YEAR'] = df['DATE'].dt.year
            
            # Sort by date to maintain order
            df.sort_values('DATE', inplace=True)
            
            years_to_delete = set()
            total_years = df['YEAR'].nunique()
            
            # Check for years with 100+ consecutive -9999 in 'LE_F_MDS'
            for year, group in df.groupby('YEAR'):
                le_values = group['LE_F_MDS'].values
                
                if len(le_values) < 100:
                    # Not enough data points to have 100 consecutive values
                    continue
                
                consecutive_count = 0
                for val in le_values:
                    if val == -9999:
                        consecutive_count += 1
                        if consecutive_count >= 100:
                            years_to_delete.add(year)
                            break
                    else:
                        consecutive_count = 0
            
            # Remove data for identified years
            if years_to_delete:
                original_rows = len(df)
                df = df[~df['YEAR'].isin(years_to_delete)]
                removed_rows = original_rows - len(df)
                print(f"  Removed years: {sorted(years_to_delete)} | Rows removed: {removed_rows}")
                print(f"  Remaining years: {total_years - len(years_to_delete)} / {total_years}")
            else:
                print("  No years meet removal criteria; all data retained")
            
            # Drop helper columns and save cleaned DataFrame
            df.drop(columns=['DATE', 'YEAR'], inplace=True)
            df.to_csv(output_path, index=False)
            print(f"  Processed file saved to: {output_path}")
        
        except Exception as e:
            print(f"  Processing failed: {e}")
            error_log = output_dir / "processing_errors.log"
            with open(error_log, 'a') as log:
                log.write(f"Error processing {file.name}: {e}\n")

if __name__ == "__main__":
    # Example usage - replace with your folder paths
    input_folder = "your/input/folder/path"
    output_folder = "your/output/folder/path"  # Can be None, then defaults to 'processed'
    
    process_csv_folder(input_folder, output_folder)
