"""
Configuration settings for the Land Disturbance Detection system.
"""
import os
from typing import Dict, Any

class Config:
    # Database settings
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_PORT = os.getenv('DB_PORT', '5432')
    DB_USER = os.getenv('DB_USER', 'user')
    DB_PASSWORD = os.getenv('DB_PASSWORD', 'pass')
    DB_NAME = os.getenv('DB_NAME', 'landdetect')
    
    # Sentinel-2 API settings
    SENTINEL_USERNAME = os.getenv('SENTINEL_USERNAME', '')
    SENTINEL_PASSWORD = os.getenv('SENTINEL_PASSWORD', '')
    
    # Detection thresholds
    ROAD_DETECTION_THRESHOLD = float(os.getenv('ROAD_DETECTION_THRESHOLD', '0.15'))
    NDVI_THRESHOLD = float(os.getenv('NDVI_THRESHOLD', '0.1'))
    NDVI_DROP_THRESHOLD = float(os.getenv('NDVI_DROP_THRESHOLD', '0.2'))
    
    # Area of Interest (default: Pune, India area)
    DEFAULT_AOI = {
        "type": "Polygon",
        "coordinates": [
            [[73.8, 18.5], [73.9, 18.5], [73.9, 18.6], [73.8, 18.6], [73.8, 18.5]]
        ]
    }
    
    # Map settings
    DEFAULT_MAP_CENTER = [18.52, 73.86]
    DEFAULT_ZOOM = 12
    
    @property
    def database_url(self) -> str:
        return f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
    
    @classmethod
    def get_detection_params(cls) -> Dict[str, Any]:
        return {
            'road_threshold': cls.ROAD_DETECTION_THRESHOLD,
            'ndvi_threshold': cls.NDVI_THRESHOLD,
            'ndvi_drop_threshold': cls.NDVI_DROP_THRESHOLD
        }

config = Config()