# src/detect_holes.py

def detect_holes(ndvi_prev, ndvi_curr, ndbi_curr):
    mask = (ndvi_curr < 0.1) & ((ndvi_prev - ndvi_curr) > 0.2) & (ndbi_curr < 0.1)
    # Optionally add brightness threshold
    return mask
