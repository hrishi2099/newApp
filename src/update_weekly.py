import os
import glob
import rasterio
from rasterio.features import shapes
from shapely.geometry import shape, LineString, Polygon
from shapely.wkb import dumps
import numpy as np
from datetime import datetime

# Local imports
from download_images import download_sentinel_images
from detect_changes import calculate_index, detect_new_roads
from detect_holes import detect_holes
from db_utils import Session, RoadDetection, HoleDetection

def find_band_file(product_dir, band_name):
    """
    Finds a specific band file (e.g., 'B04', 'B08') within a Sentinel-2 SAFE directory.
    Assumes .jp2 format.
    """
    # Sentinel-2 structure: /GRANULE/<GranuleID>/IMG_DATA/R10m/T*_B04_*.jp2
    # We search recursively
    search_pattern = os.path.join(product_dir, "**", f"*{band_name}*.jp2")
    files = glob.glob(search_pattern, recursive=True)
    
    # Filter for 10m resolution if multiple exist (B04/B08 are 10m, B11 is 20m - might need resampling)
    # For MVP, just take the first one that matches the band name strongly
    for f in files:
        if band_name in os.path.basename(f):
            return f
    return None

def process_product(product_path):
    """
    Extracts NDVI and NDBI from a Sentinel-2 product directory.
    """
    print(f"Processing product: {product_path}")
    
    # Identify Band Files
    # B04 = Red, B08 = NIR (for NDVI)
    # B11 = SWIR (for NDBI)
    
    path_b04 = find_band_file(product_path, "B04")
    path_b08 = find_band_file(product_path, "B08")
    path_b11 = find_band_file(product_path, "B11")
    
    if not all([path_b04, path_b08, path_b11]):
        print(f"Missing bands in {product_path}. Skipping.")
        return None

    # Calculate Indices
    # NDVI = (B8 - B4) / (B8 + B4)
    ndvi = calculate_index(path_b08, path_b04)
    
    # NDBI = (B11 - B8) / (B11 + B8)
    # Note: B11 is usually 20m, B08 is 10m. calculate_index will fail if shapes differ.
    # We should really resample. For this prototype, we'll try to find 20m B8 or assume pre-processing.
    # WORKAROUND: If shapes differ, we skip NDBI or resize. 
    # For now, we assume standard Sentinel-2 structure where we might need to upscale B11 or downscale B08.
    # Let's check shapes first inside calculate_index (it raises error).
    # To be safe, let's try to handle it.
    
    try:
        ndbi = calculate_index(path_b11, path_b08)
    except ValueError:
        # Simple resampling for prototype if dimensions mismatch
        # This is non-trivial without re-reading. 
        # For MVP, we simply log error and skip NDBI-based detection if sizes don't match.
        print("Warning: Band dimensions mismatch for NDBI (B11 vs B08). Skipping NDBI.")
        ndbi = None

    # specific logic to get date from product name or metadata could go here
    # For now, we assume the product folder name contains the date: S2A_MSIL2A_20231217...
    try:
        date_str = os.path.basename(product_path).split("_")[2][:8] # YYYYMMDD
    except:
        date_str = "unknown"

    # Get transform/crs from one of the files
    with rasterio.open(path_b04) as src:
        transform = src.transform
        crs = src.crs

    return {
        "date": date_str,
        "ndvi": ndvi,
        "ndbi": ndbi,
        "transform": transform,
        "crs": crs
    }

def vectorise_mask(mask, transform, feature_type="polygon"):
    """
    Converts a boolean mask to GeoAlchemy-compatible WKB elements.
    """
    results = []
    # shapes returns (geojson_geometry, value)
    for geom, val in shapes(mask.astype('uint8'), transform=transform):
        if val == 1:
            s_geom = shape(geom)
            if feature_type == "line":
                # Convert polygon to linestring (boundary) or skeletonize
                # For roads from 'detect_changes', we have 'edges'. 
                # Edges from canny are 1-pixel wide lines usually.
                # shapes() returns Polygons for pixels. We can take the centroid or boundary.
                # Simplified: take the boundary.
                results.append(s_geom.boundary) # This might be MultiLineString
            else:
                results.append(s_geom)
    return results

def run_weekly(aoi_geojson, data_dir="data"):
    # 1. Download images
    # Note: Using dummy credentials for the example. User must provide real ones.
    print("Downloading images...")
    try:
        # Assuming user provided creds via env vars or similar, for now placeholder
        download_sentinel_images(aoi_geojson, "user", "pass", data_dir)
    except Exception as e:
        print(f"Download failed (might need real credentials): {e}")
        # Proceeding if files exist locally
    
    # 2. List products
    products = glob.glob(os.path.join(data_dir, "*.SAFE"))
    if len(products) < 2:
        print("Not enough data for change detection (need at least 2 timeframes).")
        return

    # Sort by name (which usually includes date)
    products.sort()
    
    # Pick last two
    prod_prev = products[-2]
    prod_curr = products[-1]
    
    data_prev = process_product(prod_prev)
    data_curr = process_product(prod_curr)
    
    if not data_prev or not data_curr:
        print("Failed to process product data.")
        return

    # 3. Detect Changes
    session = Session()
    timestamp = datetime.now().isoformat()

    # Roads
    if data_prev['ndbi'] is not None and data_curr['ndbi'] is not None:
        print("Detecting roads...")
        edges = detect_new_roads(data_prev['ndbi'], data_curr['ndbi'])
        road_geoms = vectorise_mask(edges, data_curr['transform'], feature_type="line")
        
        for geom in road_geoms:
            # WKBElement wrapper might be needed depending on GeoAlchemy version
            # But usually passing the WKB hex or string works.
            # Using WKT for simplicity if supported, or WKB.
            # GeoAlchemy2 prefers WKB or WKT string.
            rd = RoadDetection(
                geom=geom.wkt, # Using WKT
                timestamp=timestamp,
                score=1.0 # Placeholder
            )
            session.add(rd)

    # Holes
    if data_prev['ndvi'] is not None and data_curr['ndvi'] is not None and data_curr['ndbi'] is not None:
        print("Detecting holes...")
        # Note: detect_holes requires arrays to be same shape.
        holes_mask = detect_holes(data_prev['ndvi'], data_curr['ndvi'], data_curr['ndbi'])
        hole_geoms = vectorise_mask(holes_mask, data_curr['transform'], feature_type="polygon")
        
        for geom in hole_geoms:
            hd = HoleDetection(
                geom=geom.wkt,
                timestamp=timestamp,
                score=1.0
            )
            session.add(hd)

    session.commit()
    session.close()
    print("Update complete.")

if __name__ == "__main__":
    # Dummy AOI for testing
    dummy_aoi = {
        "type": "Polygon",
        "coordinates": [
            [[73.8, 18.5], [73.9, 18.5], [73.9, 18.6], [73.8, 18.6], [73.8, 18.5]]
        ]
    }
    run_weekly(dummy_aoi)