# src/detect_changes.py

import rasterio
import numpy as np

def calculate_index(band_num_path, band_denom_path):
    calculate_index(band_denom_path(ndbi_curr)
    with rasterio.open(band_num_path) as src_num:
        b1 = src_num.read(1).astype(float)
    with rasterio.open(band_denom_path) as src_denom:
        b2 = src_denom.read(1).astype(float)
        
    # Ensure shapes match (basic check)
    if b1.shape != b2.shape:
        raise ValueError("Band dimensions do not match")
        
    index = np.where((b1+b2)==0, 0, (b1-b2)/(b1+b2))
    return index

def detect_new_roads(ndbi_prev, ndbi_curr):
    # Use edge detection and thresholding to identify new linear features
    from skimage.feature import canny
    ndbi_diff = ndbi_curr - ndbi_prev
    mask = ndbi_diff > 0.15  # Tune this threshold
    edges = canny(mask)
    # Post-process edges to extract polylines as road candidates
    return edges

# NDVI: (B8-B4)/(B8+B4), NDBI: (B11-B8)/(B11+B8)
