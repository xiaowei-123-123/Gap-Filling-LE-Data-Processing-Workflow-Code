import os
import pandas as pd

# List of column pairs to process: (original_column, paired_column)
column_pairs = [
    ("TA", "TE"),
    ("VPD", "vpd"),
    ("PA", "pa"),
    ("WS", "wind"),
    ("RH", "RHH"),
    ("NETRAD", "netrad"),
    ("G", "Qg_tavg")
]

def process_csv_files(source_directory, target_directory):
    # Ensure target directory exists
    if not os.path.exists(target_directory):
        os.makedirs(target_directory)
    
    # Initialize a dictionary to accumulate dataframes for each column type
    data_frames = {col_pair[0]: pd.DataFrame() for col_pair in column_pairs}
    
    # Iterate through all CSV files in the source directory
    for filename in os.listdir(source_directory):
        if filename.endswith('.csv'):
            filepath = os.path.join(source_directory, filename)
            data = pd.read_csv(filepath)
            
            for col_1, col_2 in column_pairs:
                if col_1 in data.columns:
                    # Extract rows where col_1 is not -9999 (assumed invalid value)
                    filtered_data = data[data[col_1] != -9999][[col_1, col_2]]
                    # Append to the accumulated DataFrame
                    data_frames[col_1] = pd.concat([data_frames[col_1], filtered_data], ignore_index=True)

    # For each column type, randomly sample 10% of rows if data exists and save to CSV
    for col, df in data_frames.items():
        sampled_data = df.sample(frac=0.1) if len(df) > 0 else pd.DataFrame()
        target_filepath = os.path.join(target_directory, f"{col}.csv")
        sampled_data.to_csv(target_filepath, index=False)

# Replace below paths with your own directories
source_directory = "/path/to/source/csv_directory"
target_directory = "/path/to/target/output_directory"

process_csv_files(source_directory, target_directory)
