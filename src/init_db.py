#!/usr/bin/env python3
"""
Database initialization script for Land Disturbance Detection system.
Creates the necessary tables and extensions.
"""

from sqlalchemy import create_engine, text
from db_utils import Base, engine
import os

def init_database():
    """Initialize the database with PostGIS extension and create tables."""
    
    print("Initializing database...")
    
    try:
        # Create PostGIS extension
        with engine.connect() as conn:
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis;"))
            conn.commit()
            print("✓ PostGIS extension created")
        
        # Create all tables
        Base.metadata.create_all(engine)
        print("✓ Database tables created")
        
        print("Database initialization completed successfully!")
        
    except Exception as e:
        print(f"Error initializing database: {e}")
        raise

if __name__ == "__main__":
    init_database()