# src/download_images.py

from sentinelsat import SentinelAPI, geojson_to_wkt
from datetime import date, timedelta

def download_sentinel_images(aoi_geojson, username, password, out_dir):
    api = SentinelAPI(username, password, 'https://scihub.copernicus.eu/dhus')
    footprint = geojson_to_wkt(aoi_geojson)
    today = date.today()
    lastweek = today - timedelta(days=7)
    products = api.query(footprint,
                         date=(lastweek, today),
                         
                         platformname='Sentinel-2',
                         producttype='S2MSI2A',
                         cloudcoverpercentage=(0, 30))
    api.download_all(products, out_dir)
    
