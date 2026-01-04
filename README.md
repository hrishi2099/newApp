# Land Disturbance Detection System

A web application that detects disturbances and changes in plots or land using satellite imagery analysis. The system monitors land changes, identifies new roads, and detects excavations/holes using Sentinel-2 satellite data.

## Features

- **Real-time Land Monitoring**: Automated detection of land changes using satellite imagery
- **Road Detection**: Identifies newly constructed roads using NDBI (Normalized Difference Built-up Index)
- **Excavation Detection**: Detects holes and excavations by analyzing vegetation loss
- **Interactive Map**: Web-based interface with Leaflet for visualizing detected changes
- **Automated Updates**: Weekly scheduled updates to download and process new satellite imagery
- **RESTful API**: FastAPI backend for data access and integration

## Technology Stack

- **Backend**: Python, FastAPI, SQLAlchemy
- **Database**: PostgreSQL with PostGIS extension
- **Frontend**: HTML, CSS, JavaScript, Leaflet.js
- **Image Processing**: Rasterio, NumPy, scikit-image
- **Satellite Data**: Sentinel-2 imagery via SentinelSat
- **Deployment**: Docker, Docker Compose

## Architecture

```
├── src/
│   ├── api.py              # FastAPI REST API
│   ├── db_utils.py         # Database models and connection
│   ├── detect_changes.py   # Road detection algorithms
│   ├── detect_holes.py     # Excavation detection algorithms
│   ├── download_images.py  # Sentinel-2 image downloader
│   ├── update_weekly.py    # Automated weekly processing
│   └── init_db.py          # Database initialization
├── frontend/
│   └── index.html          # Web interface
├── db/
│   └── docker-compose.yml  # Docker configuration
└── data/                   # Satellite imagery storage
```

## Setup Instructions

### Prerequisites

- Docker and Docker Compose
- Copernicus Open Access Hub account (for Sentinel-2 data)
  - Register at: https://scihub.copernicus.eu/dhus/#/self-registration

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd <project-directory>
   ```

2. **Start the services**
   ```bash
   cd db
   docker-compose up -d
   ```

3. **Initialize the database**
   ```bash
   docker-compose exec api python init_db.py
   ```

4. **Access the application**
   - Web Interface: http://localhost:8000/static/index.html
   - API Documentation: http://localhost:8000/docs

### Configuration

1. **Set Sentinel-2 Credentials**
   
   Edit `src/update_weekly.py` and add your credentials:
   ```python
   download_sentinel_images(aoi_geojson, "your_username", "your_password", data_dir)
   ```

2. **Define Area of Interest (AOI)**
   
   Modify the AOI coordinates in `src/update_weekly.py`:
   ```python
   dummy_aoi = {
       "type": "Polygon",
       "coordinates": [
           [[lon1, lat1], [lon2, lat2], [lon3, lat3], [lon4, lat4], [lon1, lat1]]
       ]
   }
   ```

## Usage

### Manual Processing

Run the weekly update script manually:
```bash
docker-compose exec api python update_weekly.py
```

### API Endpoints

- `GET /` - API status
- `GET /roads/latest` - Get latest road detections (GeoJSON)
- `GET /holes/latest` - Get latest excavation detections (GeoJSON)
- `GET /roads/history` - Get historical road data
- `GET /holes/history` - Get historical excavation data

### Web Interface

The web interface provides:
- Interactive map with detected changes
- Layer controls to toggle roads and excavations
- Statistics dashboard
- Auto-refresh every 5 minutes
- Popup information for each detection

## How It Works

1. **Data Acquisition**: Downloads Sentinel-2 satellite imagery for the specified area
2. **Index Calculation**: Computes NDVI and NDBI from multispectral bands
3. **Change Detection**: Compares temporal imagery to identify changes
4. **Feature Extraction**: Vectorizes detected changes into geometric features
5. **Storage**: Saves detections to PostGIS database
6. **Visualization**: Displays results on interactive web map

### Detection Algorithms

**Road Detection**:
- Uses NDBI (Normalized Difference Built-up Index)
- Formula: (B11 - B8) / (B11 + B8)
- Applies edge detection to identify linear features
- Threshold: NDBI difference > 0.15

**Excavation Detection**:
- Uses NDVI (Normalized Difference Vegetation Index)
- Formula: (B8 - B4) / (B8 + B4)
- Identifies areas with vegetation loss
- Criteria: NDVI < 0.1 and NDVI drop > 0.2

## Development

### Running Locally (without Docker)

1. Install dependencies:
   ```bash
   pip install -r src/requirements.txt
   ```

2. Start PostgreSQL with PostGIS

3. Set environment variable:
   ```bash
   export DB_HOST=localhost
   ```

4. Initialize database:
   ```bash
   python src/init_db.py
   ```

5. Run API server:
   ```bash
   cd src
   uvicorn api:app --reload
   ```

### Testing

Test the API endpoints:
```bash
curl http://localhost:8000/
curl http://localhost:8000/roads/latest
curl http://localhost:8000/holes/latest
```

## Troubleshooting

**Database connection issues**:
- Ensure PostgreSQL container is running: `docker-compose ps`
- Check logs: `docker-compose logs db`

**No detections appearing**:
- Verify satellite data is downloaded to `data/` directory
- Check that images cover your AOI
- Review detection thresholds in `detect_changes.py` and `detect_holes.py`

**Band dimension mismatch**:
- Sentinel-2 bands have different resolutions (10m, 20m)
- The system handles this automatically, but may skip NDBI if issues occur

## Future Enhancements

- [ ] User authentication and authorization
- [ ] Custom AOI drawing on map
- [ ] Historical timeline slider
- [ ] Email alerts for new detections
- [ ] Export detections as Shapefile/GeoJSON
- [ ] Machine learning-based classification
- [ ] Multi-temporal analysis
- [ ] Mobile responsive design

## License

[Add your license here]

## Contributing

[Add contribution guidelines here]

## Contact

[Add contact information here]
