import os
import pandas as pd
import rasterio
import numpy as np
from tqdm import tqdm
import glob

def extract_tiff_value(tiff_path, lon, lat):
    """Extract raster value from TIFF file at the given longitude and latitude."""
    try:
        with rasterio.open(tiff_path) as src:
            # Convert lon/lat to raster row and column
            row, col = src.index(lon, lat)
            
            # Check whether the location is within raster bounds
            if 0 <= row < src.height and 0 <= col < src.width:
                # Read the raster value at the specified location
                window = rasterio.windows.Window(col, row, 1, 1)
                value = src.read(1, window=window)[0, 0]
                return value
            else:
                return np.nan
    except Exception as e:
        print(f"Error processing file {tiff_path}: {e}")
        return np.nan

def process_csv_files(csv_dir, tiff_dir, output_dir):
    """Process all CSV files in a directory by extracting raster values from corresponding TIFFs."""
    # Create output directory if it does not exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Get all CSV files in the input directory
    csv_files = glob.glob(os.path.join(csv_dir, "*.csv"))
    
    # Collect all unique timestamps from all CSV files
    all_timestamps = set()
    for file in csv_files:
        df = pd.read_csv(file)
        all_timestamps.update(df['TIMESTAMP_START'].astype(str))
    
    # Map timestamps to available TIFF file paths
    tiff_map = {}
    for timestamp in all_timestamps:
        tiff_path = os.path.join(tiff_dir, f"{timestamp}.tif")
        if os.path.exists(tiff_path):
            tiff_map[timestamp] = tiff_path
    
    # Process each CSV file
    for file in tqdm(csv_files, desc="Processing CSV files"):
        df = pd.read_csv(file)
        df['variable name'] = np.nan  # Add new column for extracted values
        
        # Iterate through rows
        for idx, row in tqdm(df.iterrows(), total=len(df), desc=f"Processing {os.path.basename(file)}", leave=False):
            timestamp = str(row['TIMESTAMP_START'])
            lon = row['Longitude']
            lat = row['Latitude']
            
            if timestamp in tiff_map:
                value = extract_tiff_value(tiff_map[timestamp], lon, lat)
                df.at[idx, 'variable name'] = value
        
        # Save the updated DataFrame to output folder
        output_path = os.path.join(output_dir, os.path.basename(file))
        df.to_csv(output_path, index=False)
        print(f"Saved: {output_path}")

if __name__ == "__main__":
    # Configure your directories here
    csv_directory = "/path/to/csv/folder"
    tiff_directory = "/path/to/tiff/folder"
    output_directory = "/path/to/output/folder"
    
    # Run processing
    process_csv_files(csv_directory, tiff_directory, output_directory)
    print("Processing finished! Results saved to:", output_directory)
