from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from datetime import datetime, timedelta
from typing import Optional
import json
import logging
from db_utils import RoadDetection, HoleDetection, Session
from config import config

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Land Disturbance Detection API", 
    version="1.0.0",
    description="API for detecting land changes using satellite imagery"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files (frontend)
app.mount("/static", StaticFiles(directory="../frontend"), name="static")

@app.get("/")
def read_root():
    return {
        "message": "Land Disturbance Detection API", 
        "status": "running",
        "version": "1.0.0",
        "endpoints": {
            "roads": "/roads/latest",
            "holes": "/holes/latest", 
            "stats": "/stats",
            "health": "/health"
        }
    }

@app.get("/health")
def health_check():
    """Health check endpoint for monitoring."""
    try:
        session = Session()
        session.execute("SELECT 1")
        session.close()
        return {"status": "healthy", "database": "connected", "timestamp": datetime.now().isoformat()}
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail="Service unavailable")

@app.get("/stats")
def get_statistics():
    """Get overall statistics about detections."""
    session = Session()
    try:
        road_count = session.query(RoadDetection).count()
        hole_count = session.query(HoleDetection).count()
        
        # Get latest detection timestamps
        latest_road = session.query(RoadDetection.timestamp).order_by(desc(RoadDetection.id)).first()
        latest_hole = session.query(HoleDetection.timestamp).order_by(desc(HoleDetection.id)).first()
        
        return {
            "total_roads": road_count,
            "total_holes": hole_count,
            "latest_road_detection": latest_road[0] if latest_road else None,
            "latest_hole_detection": latest_hole[0] if latest_hole else None,
            "last_updated": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting statistics: {e}")
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    finally:
        session.close()

@app.get("/roads/latest")
def get_latest_roads(limit: Optional[int] = Query(None, description="Limit number of results")):
    """Get latest road detections with optional limit."""
    session = Session()
    try:
        query = session.query(
            func.ST_AsGeoJSON(RoadDetection.geom).label('geometry'), 
            RoadDetection.timestamp, 
            RoadDetection.score,
            RoadDetection.id
        ).order_by(desc(RoadDetection.id))
        
        if limit:
            query = query.limit(limit)
            
        features = []
        for row in query.all():
            try:
                features.append({
                    "type": "Feature",
                    "geometry": json.loads(row.geometry),
                    "properties": {
                        "id": row.id,
                        "timestamp": row.timestamp,
                        "score": float(row.score) if row.score else 0.0,
                        "type": "road"
                    }
                })
            except (json.JSONDecodeError, ValueError) as e:
                logger.error(f"Error processing road geometry: {e}")
                continue
        
        return {"type": "FeatureCollection", "features": features, "count": len(features)}
    except Exception as e:
        logger.error(f"Error getting roads: {e}")
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    finally:
        session.close()

@app.get("/holes/latest")
def get_latest_holes(limit: Optional[int] = Query(None, description="Limit number of results")):
    """Get latest hole/excavation detections with optional limit."""
    session = Session()
    try:
        query = session.query(
            func.ST_AsGeoJSON(HoleDetection.geom).label('geometry'), 
            HoleDetection.timestamp, 
            HoleDetection.score,
            HoleDetection.id
        ).order_by(desc(HoleDetection.id))
        
        if limit:
            query = query.limit(limit)
            
        features = []
        for row in query.all():
            try:
                features.append({
                    "type": "Feature",
                    "geometry": json.loads(row.geometry),
                    "properties": {
                        "id": row.id,
                        "timestamp": row.timestamp,
                        "score": float(row.score) if row.score else 0.0,
                        "type": "hole"
                    }
                })
            except (json.JSONDecodeError, ValueError) as e:
                logger.error(f"Error processing hole geometry: {e}")
                continue
        
        return {"type": "FeatureCollection", "features": features, "count": len(features)}
    except Exception as e:
        logger.error(f"Error getting holes: {e}")
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    finally:
        session.close()

@app.get("/roads/history")
def get_road_history(days: int = Query(30, description="Number of days to look back")):
    """Get historical road detections for specified number of days."""
    session = Session()
    try:
        cutoff_date = (datetime.now() - timedelta(days=days)).isoformat()
        query = session.query(
            func.ST_AsGeoJSON(RoadDetection.geom).label('geometry'), 
            RoadDetection.timestamp, 
            RoadDetection.score,
            RoadDetection.id
        ).filter(RoadDetection.timestamp >= cutoff_date).order_by(desc(RoadDetection.id))
        
        features = []
        for row in query.all():
            try:
                features.append({
                    "type": "Feature",
                    "geometry": json.loads(row.geometry),
                    "properties": {
                        "id": row.id,
                        "timestamp": row.timestamp,
                        "score": float(row.score) if row.score else 0.0,
                        "type": "road"
                    }
                })
            except (json.JSONDecodeError, ValueError) as e:
                logger.error(f"Error processing road geometry: {e}")
                continue
        
        return {"type": "FeatureCollection", "features": features, "count": len(features), "days": days}
    except Exception as e:
        logger.error(f"Error getting road history: {e}")
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    finally:
        session.close()

@app.get("/holes/history")
def get_hole_history(days: int = Query(30, description="Number of days to look back")):
    """Get historical hole detections for specified number of days."""
    session = Session()
    try:
        cutoff_date = (datetime.now() - timedelta(days=days)).isoformat()
        query = session.query(
            func.ST_AsGeoJSON(HoleDetection.geom).label('geometry'), 
            HoleDetection.timestamp, 
            HoleDetection.score,
            HoleDetection.id
        ).filter(HoleDetection.timestamp >= cutoff_date).order_by(desc(HoleDetection.id))
        
        features = []
        for row in query.all():
            try:
                features.append({
                    "type": "Feature",
                    "geometry": json.loads(row.geometry),
                    "properties": {
                        "id": row.id,
                        "timestamp": row.timestamp,
                        "score": float(row.score) if row.score else 0.0,
                        "type": "hole"
                    }
                })
            except (json.JSONDecodeError, ValueError) as e:
                logger.error(f"Error processing hole geometry: {e}")
                continue
        
        return {"type": "FeatureCollection", "features": features, "count": len(features), "days": days}
    except Exception as e:
        logger.error(f"Error getting hole history: {e}")
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    finally:
        session.close()