#!/bin/bash

echo "🚀 Starting Land Disturbance Detection System..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Navigate to db directory
cd db

# Start services
echo "📦 Starting database and API services..."
docker-compose up -d

# Wait for database to be ready
echo "⏳ Waiting for database to be ready..."
sleep 10

# Initialize database
echo "🗄️ Initializing database..."
docker-compose exec -T api python init_db.py

echo "✅ System started successfully!"
echo ""
echo "🌐 Access the web interface at: http://localhost:8000/static/index.html"
echo "📚 API documentation at: http://localhost:8000/docs"
echo ""
echo "To stop the system, run: docker-compose down"