import os
from osgeo import gdal

def resample_tiff():
    # Define input and output folder paths (modify as needed)
    input_folder = "/path/to/input/folder"
    output_folder = "/path/to/output/folder"
    
    # Create output directory if it doesn't exist
    os.makedirs(output_folder, exist_ok=True)
    
    # Collect all TIFF files in the input directory
    tif_files = [f for f in os.listdir(input_folder) 
                 if f.lower().endswith('.tif') and os.path.isfile(os.path.join(input_folder, f))]
    
    if not tif_files:
        print(f"No TIFF files found in folder: {input_folder}")
        return
    
    print(f"Found {len(tif_files)} TIFF files. Starting processing...")
    
    for i, tif_file in enumerate(tif_files, 1):
        input_path = os.path.join(input_folder, tif_file)
        output_path = os.path.join(output_folder, tif_file)
        
        print(f"\nProcessing file ({i}/{len(tif_files)}): {tif_file}")
        
        # Open source raster dataset
        src_ds = gdal.Open(input_path)
        if src_ds is None:
            print(f"  Failed to open file: {input_path}")
            continue
        
        # Retrieve original geotransform to get pixel size
        geo_transform = src_ds.GetGeoTransform()
        if geo_transform:
            print(f"  Original resolution: X={abs(geo_transform[1]):.6f}, Y={abs(geo_transform[5]):.6f}")
        else:
            print("  Warning: Unable to get original geotransform information")
        
        # Configuration for resampling with cubic interpolation
        warp_options = gdal.WarpOptions(
            xRes=0.01,                 # Target resolution in X direction
            yRes=0.01,                 # Target resolution in Y direction
            resampleAlg=gdal.GRA_Cubic,  # Cubic resampling method
            format='GTiff',
            targetAlignedPixels=True,
            multithread=True,
            creationOptions=['COMPRESS=LZW', 'TILED=YES', 'BIGTIFF=IF_SAFER']
        )
        
        print("  Resampling to 0.01 degree resolution...")
        result = gdal.Warp(
            destNameOrDestDS=output_path,
            srcDSOrSrcDSTab=src_ds,
            options=warp_options
        )
        
        if result:
            result.FlushCache()
            result = None  # Close the dataset
            if os.path.exists(output_path):
                ds = gdal.Open(output_path)
                gt = ds.GetGeoTransform()
                print(f"  Completed! Output resolution: X={gt[1]:.6f}, Y={abs(gt[5]):.6f}")
                ds = None
            else:
                print("  Error: Output file was not created")
        else:
            print("  Resampling failed")
        
        src_ds = None  # Close source dataset
    
    print(f"\nProcessing finished. Results saved in: {output_folder}")

if __name__ == "__main__":
    # Run the function directly
    resample_tiff()
