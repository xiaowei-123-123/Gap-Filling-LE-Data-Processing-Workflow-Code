import pandas as pd
import os

# Define the original folder path containing source CSV files
original_folder_path = r'/path/to/original/csv_files'

# Define the target folder path to save processed CSV files
target_folder_path = r'/path/to/target/processed_files'

# Create target folder if it doesn't exist
if not os.path.exists(target_folder_path):
    os.makedirs(target_folder_path)

# Loop through all CSV files in the original folder
for file_name in os.listdir(original_folder_path):
    if file_name.endswith('.csv'):
        original_file_path = os.path.join(original_folder_path, file_name)
        target_file_path = os.path.join(target_folder_path, file_name)  # Path for saving the updated file
        
        # Read the CSV file into a DataFrame
        df = pd.read_csv(original_file_path)
        
        # Data processing logic:
        # For each target column, use the original column value if valid (not -9999);
        # otherwise fallback to the paired alternative column.
        df['All_NETRAD'] = df['NETRAD'].where(df['NETRAD'] != -9999, df['netrad'])
        df['All_G_F'] = df['G'].where(df['G'] != -9999, df['Qg_tavg'])
        df['All_TA_F'] = df['TA'].where(df['TA'] != -9999, df['TE'])
        df['All_VPD_F'] = df['VPD'].where(df['VPD'] != -9999, df['vpd'])
        df['All_PA_F'] = df['PA'].where(df['PA'] != -9999, df['pa'])
        df['All_WS_F'] = df['WS'].where(df['WS'] != -9999, df['wind'])
        df['All_RH'] = df['RH'].where(df['RH'] != -9999, df['RHH'])
        df['All_USTAR'] = df['USTAR'].where(df['USTAR'] != -9999, df['ustar'])
        
        # Replace -9999 in 'LE' column with pandas NA for missing values
        df['LEgap'] = df['LE'].replace(-9999, pd.NA)
        
        # Save the updated DataFrame to the target folder
        df.to_csv(target_file_path, index=False)

print("Processing completed! All files have been updated and saved.")
