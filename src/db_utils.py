# src/db_utils.py

from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime
from sqlalchemy.orm import sessionmaker
from geoalchemy2 import Geometry
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import os

Base = declarative_base()

class RoadDetection(Base):
    __tablename__ = 'roads'
    id = Column(Integer, primary_key=True)
    geom = Column(Geometry('LINESTRING'))
    timestamp = Column(String)
    score = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

class HoleDetection(Base):
    __tablename__ = 'holes'
    id = Column(Integer, primary_key=True)
    geom = Column(Geometry('POLYGON'))
    timestamp = Column(String)
    score = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

# Setup engine
# Use 'db' as host if running in docker (default), or 'localhost' if running locally
db_host = os.environ.get('DB_HOST', 'localhost')
db_port = os.environ.get('DB_PORT', '5432')
db_user = os.environ.get('DB_USER', 'user')
db_password = os.environ.get('DB_PASSWORD', 'pass')
db_name = os.environ.get('DB_NAME', 'landdetect')

database_url = f'postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}'
engine = create_engine(database_url)
Session = sessionmaker(bind=engine)
