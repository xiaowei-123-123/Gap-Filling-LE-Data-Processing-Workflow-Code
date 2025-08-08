import pandas as pd
import numpy as np
import os
import glob
from tqdm import tqdm

# Constants for calculations
Cp = 1.004  # kJ/kg·K (specific heat at constant pressure)
λ = 2.45    # kJ/kg (latent heat of vaporization)
ε = 0.622   # Ratio of molecular weight of water vapor/dry air
k = 0.41    # von Karman constant
Z = 10      # Measurement height (m)

# Calculate slope of saturation vapor pressure curve at temperature t (°C)
def calculate_delta(t_celsius):
    es = 0.6108 * np.exp(17.27 * t_celsius / (t_celsius + 237.3))
    return 4098 * es / (t_celsius + 237.3) ** 2

# Calculate psychrometric constant gamma given pressure p (kPa)
def calculate_gamma(p):
    return Cp * p / (ε * λ)

# Calculate candidate ETgap for gap filling from reference row (obs_row) and target row (row)
def calculate_et_gap(row, obs_row):
    numerator = (row['All_NETRAD'] - row['All_G_F']) * calculate_delta(row['All_TA_F'])
    denominator = (obs_row['All_NETRAD'] - obs_row['All_G_F']) * calculate_delta(obs_row['All_TA_F'])
    gamma_ratio = (calculate_delta(obs_row['All_TA_F']) + calculate_gamma(obs_row['All_PA_F'])) / \
                  (calculate_delta(row['All_TA_F']) + calculate_gamma(row['All_PA_F']))
    beta_ratio = obs_row['Beta_star'] / row['Beta_star']

    et_gap_candidate = obs_row['LEgap1'] * (numerator / denominator) * gamma_ratio * beta_ratio
    return et_gap_candidate

def find_valid_windows(idx, data, window_options):
    """
    Find all windows that contain at least 5 valid LEgap1 values for the same year as target row.
    Return list of (start_date, end_date, valid_rows DataFrame) tuples.
    """
    valid_windows = []
    target_date = data.loc[idx, 'DATE']
    target_year = data.loc[idx, 'YEAR']

    for front_days, back_days in window_options:
        start_date = target_date - pd.Timedelta(days=front_days)
        end_date = target_date + pd.Timedelta(days=back_days)

        valid_le_rows = data[
            (data['DATE'] >= start_date) &
            (data['DATE'] <= end_date) &
            (data['LEgap1'].notna()) &
            (data['YEAR'] == target_year)
        ]

        if len(valid_le_rows) >= 5:
            valid_windows.append((start_date, end_date, valid_le_rows))

    return valid_windows

def process_file(file_path, output_folder_path, window_options, max_iterations=1000):
    data = pd.read_csv(file_path)
    data['DATE'] = pd.to_datetime(data['TIMESTAMP']).dt.date
    data['YEAR'] = pd.to_datetime(data['TIMESTAMP']).dt.year

    # Prepare necessary columns
    data['z0m'] = data['Z0M']  # roughness length for momentum (m)
    data['z0h'] = data['Z0M'] * 0.1  # roughness length for heat (m), assumed 0.1 * z0m
    data['d'] = 6.67 * data['Z0M']
    data['u'] = data['All_WS_F']
    # Avoid log of zero or negative; add small epsilon if needed
    epsilon_log = 1e-6
    log_term1 = np.log((Z - data['d'] + epsilon_log) / (data['z0m'] + epsilon_log))
    log_term2 = np.log((Z - data['d'] + epsilon_log) / (data['z0h'] + epsilon_log))
    data['ra'] = (log_term1 * log_term2) / (k ** 2 * data['u'])
    
    data['TA_K'] = data['All_TA_F'] + 273.15  # Convert temperature to Kelvin
    
    data['Delta'] = calculate_delta(data['All_TA_F'])
    data['Gamma'] = calculate_gamma(data['All_PA_F'])
    data['p'] = data['All_PA_F'] / (0.287 * data['TA_K'])  # Air density approx.
    
    data['Beta_star'] = 1 / (1 + (data['p'] * Cp * data['All_VPD_F']) / 
                            ((data['All_NETRAD'] - data['All_G_F']) * data['ra']))

    # Initialize columns for gap-filling
    data['fill_logo'] = False
    data['LEgap_fill'] = data['LEgap1']  # This will hold the filled values
    data['iteration_count'] = 0  # Track how many times each gap has been attempted to fill

    for iteration in range(max_iterations):
        print(f"Processing file: {os.path.basename(file_path)}, iteration {iteration +1}")
        any_changes = False

        # Find indices where LEgap1 is missing
        gap_indices = data[data['LEgap1'].isna()].index

        if len(gap_indices) == 0:
            break  # No more gaps to fill

        for idx in tqdm(gap_indices, desc=f"Iteration {iteration + 1} filling"):
            valid_windows = find_valid_windows(idx, data, window_options)

            if not valid_windows:
                data.at[idx, 'iteration_count'] += 1
                continue

            candidates = []
            for _, _, valid_le_rows in valid_windows:
                for valid_idx, valid_row in valid_le_rows.iterrows():
                    candidate_val = calculate_et_gap(data.loc[idx], valid_row)
                    if -50 <= candidate_val <= 300:
                        candidates.append(candidate_val)

            if candidates:
                mean_val = np.mean(candidates)
                data.at[idx, 'LEgap1'] = mean_val
                data.at[idx, 'LEgap_fill'] = mean_val
                data.at[idx, 'fill_logo'] = True
                any_changes = True
            else:
                data.at[idx, 'iteration_count'] += 1

        if not any_changes:
            break  # No successful fills this iteration, stop the loop

    # Entries that failed to fill after max iterations remain NaN
    data.loc[data['iteration_count'] >= max_iterations, ['LEgap1', 'fill_logo']] = [np.nan, False]

    # Save processed file
    output_file_path = os.path.join(output_folder_path, os.path.basename(file_path))
    data.to_csv(output_file_path, index=False)
    print(f"File {os.path.basename(file_path)} processed successfully.")

# Input/output directories
input_folder_path = r'/path/to/source/csv_directory'
output_folder_path = r'/path/to/target/output_directory'

# Create output folder if it doesn't exist
if not os.path.exists(output_folder_path):
    os.makedirs(output_folder_path)

# Window options: (days before, days after) relative to target date
window_options = [
    (0, 6),  # current day and next 6 days
    (1, 5),
    (2, 4),
    (3, 3),
    (4, 2),
    (5, 1),
    (6, 0)   # previous 6 days and current day
]

# Process all CSV files in input folder
csv_files = glob.glob(os.path.join(input_folder_path, '*.csv'))
if not csv_files:
    print("No CSV files found. Please check the input folder path.")
else:
    for file_path in csv_files:
        process_file(file_path, output_folder_path, window_options)

print("All files processed.")
