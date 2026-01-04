@echo off
echo 🚀 Starting Land Disturbance Detection System...

REM Check if Docker is running
docker info >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker is not running. Please start Docker first.
    pause
    exit /b 1
)

REM Navigate to db directory
cd db

REM Start services
echo 📦 Starting database and API services...
docker-compose up -d

REM Wait for database to be ready
echo ⏳ Waiting for database to be ready...
timeout /t 10 /nobreak >nul

REM Initialize database
echo 🗄️ Initializing database...
docker-compose exec -T api python init_db.py

echo ✅ System started successfully!
echo.
echo 🌐 Access the web interface at: http://localhost:8000/static/index.html
echo 📚 API documentation at: http://localhost:8000/docs
echo.
echo To stop the system, run: docker-compose down
pause