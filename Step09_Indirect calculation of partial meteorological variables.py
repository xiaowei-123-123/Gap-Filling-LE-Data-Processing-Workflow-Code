import os
import pandas as pd
import numpy as np

def calculate_rhh(Td, T):
    """
    Calculate relative humidity (%) given dew point temperature (Td, K) and air temperature (T, K).
    """
    Td_C = Td - 273.15  # Convert Kelvin to Celsius
    T_C = T - 273.15
    es = 0.6108 * np.exp((17.27 * T_C) / (T_C + 237.3))  # Saturation vapor pressure (kPa)
    ea = 0.6108 * np.exp((17.27 * Td_C) / (Td_C + 237.3)) # Actual vapor pressure (kPa)
    rhh = (ea / es) * 100  # Relative humidity in %
    return rhh

def calculate_vpd(Td, T):
    """
    Calculate vapor pressure deficit (VPD, kPa) given dew point temperature (Td, K) and air temperature (T, K).
    """
    Td_C = Td - 273.15  # Convert Kelvin to Celsius
    T_C = T - 273.15
    es = 0.6108 * np.exp((17.27 * T_C) / (T_C + 237.3))  # Saturation vapor pressure (kPa)
    ea = 0.6108 * np.exp((17.27 * Td_C) / (Td_C + 237.3)) # Actual vapor pressure (kPa)
    vpd = es - ea  # Vapor pressure deficit (kPa)
    return vpd

def convert_to_celsius(T):
    """
    Convert temperature from Kelvin to Celsius.
    """
    return T - 273.15

def convert_to_kpa(p):
    """
    Convert surface pressure from Pascal (Pa) to kiloPascal (kPa).
    """
    return p / 1000

def calculate_wind_speed(u, v):
    """
    Calculate wind speed magnitude from u and v components.
    """
    return np.sqrt(u**2 + v**2)

def calculate_net_radiation(solar_rad_sum, thermal_rad_sum, seconds_per_day=86400):
    """
    Calculate net radiation in W/m^2 given solar and thermal radiation sums (J/m^2).
    Assumes values are daily sums; converts total energy to power by dividing by seconds per day.
    """
    net_radiation_joules = solar_rad_sum + thermal_rad_sum  # Total energy (J/m^2)
    net_radiation_watts = net_radiation_joules / seconds_per_day  # Convert to W/m^2
    return net_radiation_watts

# Define the source and target directory paths (adjust accordingly)
source_directory_path = r'E:\path\to\source\csv_files'
target_directory_path = r'E:\path\to\target\processed_files'

# Create target directory if it does not exist
os.makedirs(target_directory_path, exist_ok=True)

# Process all CSV files in the source directory
for filename in os.listdir(source_directory_path):
    if filename.endswith('.csv'):
        source_file_path = os.path.join(source_directory_path, filename)
        
        # Load CSV into DataFrame
        df = pd.read_csv(source_file_path)
        
        # Define required input columns
        required_columns = [
            'dewpoint_temperature_2m', 'temperature_2m', 'surface_pressure',
            'u_component_of_wind_10m', 'v_component_of_wind_10m',
            'surface_net_solar_radiation_sum', 'surface_net_thermal_radiation_sum'
        ]
        
        # Check if all required columns are present before calculation
        if all(col in df.columns for col in required_columns):
            df['RHH'] = calculate_rhh(df['dewpoint_temperature_2m'], df['temperature_2m'])
            df['vpd'] = calculate_vpd(df['dewpoint_temperature_2m'], df['temperature_2m'])
            df['TE'] = convert_to_celsius(df['temperature_2m'])
            df['pa'] = convert_to_kpa(df['surface_pressure'])
            df['wind'] = calculate_wind_speed(df['u_component_of_wind_10m'], df['v_component_of_wind_10m'])
            df['netrad'] = calculate_net_radiation(df['surface_net_solar_radiation_sum'], df['surface_net_thermal_radiation_sum'])
            
            # Save processed DataFrame to target directory
            target_file_path = os.path.join(target_directory_path, filename)
            df.to_csv(target_file_path, index=False)

print("All CSV files have been processed successfully.")
