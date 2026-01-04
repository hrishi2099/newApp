# Deployment Guide

This guide covers different deployment scenarios for the Land Disturbance Detection webapp.

## 🚀 Quick Start (Development)

### Prerequisites
- Docker Desktop installed and running
- Git (to clone the repository)
- Copernicus Open Access Hub account

### Steps

1. **Clone and setup**
   ```bash
   git clone <repository-url>
   cd land-disturbance-detection
   ```

2. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your Sentinel-2 credentials
   ```

3. **Start services**
   ```bash
   # Windows
   start.bat
   
   # Linux/Mac
   ./start.sh
   ```

4. **Access the application**
   - Web Interface: http://localhost:8000/static/index.html
   - API Documentation: http://localhost:8000/docs

## 🏭 Production Deployment

### Option 1: Docker Compose (Recommended)

1. **Production docker-compose.yml**
   ```yaml
   version: '3.8'
   services:
     db:
       image: postgis/postgis:13-3.1
       environment:
         POSTGRES_USER: ${DB_USER}
         POSTGRES_PASSWORD: ${DB_PASSWORD}
         POSTGRES_DB: ${DB_NAME}
       volumes:
         - postgres_data:/var/lib/postgresql/data
       restart: unless-stopped
       
     api:
       build: ./src
       environment:
         - DB_HOST=db
         - DB_USER=${DB_USER}
         - DB_PASSWORD=${DB_PASSWORD}
         - DB_NAME=${DB_NAME}
         - SENTINEL_USERNAME=${SENTINEL_USERNAME}
         - SENTINEL_PASSWORD=${SENTINEL_PASSWORD}
       volumes:
         - ./data:/data
         - ./logs:/app/logs
       depends_on:
         - db
       restart: unless-stopped
       
     nginx:
       image: nginx:alpine
       ports:
         - "80:80"
         - "443:443"
       volumes:
         - ./nginx.conf:/etc/nginx/nginx.conf
         - ./ssl:/etc/nginx/ssl
       depends_on:
         - api
       restart: unless-stopped
         
   volumes:
     postgres_data:
   ```

2. **Nginx configuration**
   ```nginx
   events {
       worker_connections 1024;
   }
   
   http {
       upstream api {
           server api:8000;
       }
       
       server {
           listen 80;
           server_name your-domain.com;
           
           location / {
               proxy_pass http://api;
               proxy_set_header Host $host;
               proxy_set_header X-Real-IP $remote_addr;
           }
           
           location /static/ {
               proxy_pass http://api;
           }
       }
   }
   ```

### Option 2: Kubernetes

1. **Create namespace**
   ```bash
   kubectl create namespace land-detection
   ```

2. **Deploy PostgreSQL**
   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: postgres
     namespace: land-detection
   spec:
     replicas: 1
     selector:
       matchLabels:
         app: postgres
     template:
       metadata:
         labels:
           app: postgres
       spec:
         containers:
         - name: postgres
           image: postgis/postgis:13-3.1
           env:
           - name: POSTGRES_DB
             value: "landdetect"
           - name: POSTGRES_USER
             value: "user"
           - name: POSTGRES_PASSWORD
             valueFrom:
               secretKeyRef:
                 name: db-secret
                 key: password
   ```

3. **Deploy API**
   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: api
     namespace: land-detection
   spec:
     replicas: 2
     selector:
       matchLabels:
         app: api
     template:
       metadata:
         labels:
           app: api
       spec:
         containers:
         - name: api
           image: your-registry/land-detection-api:latest
           env:
           - name: DB_HOST
             value: "postgres-service"
   ```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DB_HOST` | Database hostname | `localhost` |
| `DB_PORT` | Database port | `5432` |
| `DB_USER` | Database username | `user` |
| `DB_PASSWORD` | Database password | `pass` |
| `DB_NAME` | Database name | `landdetect` |
| `SENTINEL_USERNAME` | Copernicus username | - |
| `SENTINEL_PASSWORD` | Copernicus password | - |
| `ROAD_DETECTION_THRESHOLD` | Road detection sensitivity | `0.15` |
| `NDVI_THRESHOLD` | NDVI threshold | `0.1` |
| `NDVI_DROP_THRESHOLD` | NDVI drop threshold | `0.2` |

### Detection Tuning

Adjust thresholds based on your area:

- **Urban areas**: Lower ROAD_DETECTION_THRESHOLD (0.1)
- **Rural areas**: Higher ROAD_DETECTION_THRESHOLD (0.2)
- **Arid regions**: Lower NDVI_THRESHOLD (0.05)
- **Tropical regions**: Higher NDVI_THRESHOLD (0.15)

## 📊 Monitoring

### Health Checks

The system provides several monitoring endpoints:

- `/health` - System health status
- `/stats` - Detection statistics
- `/` - API information

### Automated Monitoring

Run the monitoring script:

```bash
# Single check
python src/monitor.py

# Continuous monitoring
python src/monitor.py --loop
```

### Logging

Logs are written to:
- Container logs: `docker-compose logs api`
- Application logs: `./logs/` directory (if mounted)

### Metrics Collection

For production monitoring, integrate with:
- **Prometheus**: Add metrics endpoint
- **Grafana**: Create dashboards
- **ELK Stack**: Centralized logging

## 🔒 Security

### Production Security Checklist

- [ ] Change default database credentials
- [ ] Use environment variables for secrets
- [ ] Enable HTTPS with SSL certificates
- [ ] Restrict database access to API only
- [ ] Set up firewall rules
- [ ] Regular security updates
- [ ] Backup strategy implemented

### SSL/TLS Setup

1. **Get SSL certificate** (Let's Encrypt recommended)
   ```bash
   certbot certonly --webroot -w /var/www/html -d your-domain.com
   ```

2. **Update Nginx configuration**
   ```nginx
   server {
       listen 443 ssl;
       ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
       ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;
   }
   ```

## 📈 Scaling

### Horizontal Scaling

1. **API scaling**: Run multiple API containers behind load balancer
2. **Database scaling**: Use read replicas for queries
3. **Processing scaling**: Separate processing workers

### Performance Optimization

1. **Database indexing**
   ```sql
   CREATE INDEX idx_roads_timestamp ON roads(timestamp);
   CREATE INDEX idx_holes_timestamp ON holes(timestamp);
   CREATE INDEX idx_roads_geom ON roads USING GIST(geom);
   CREATE INDEX idx_holes_geom ON holes USING GIST(geom);
   ```

2. **API caching**: Add Redis for response caching
3. **CDN**: Use CDN for static assets

## 🔄 Backup & Recovery

### Database Backup

```bash
# Automated backup script
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
docker-compose exec -T db pg_dump -U user landdetect > backup_$DATE.sql
```

### Data Recovery

```bash
# Restore from backup
docker-compose exec -T db psql -U user landdetect < backup_20231220_120000.sql
```

## 🚨 Troubleshooting

### Common Issues

1. **Database connection failed**
   - Check if PostgreSQL container is running
   - Verify environment variables
   - Check network connectivity

2. **No satellite data**
   - Verify Sentinel-2 credentials
   - Check AOI coordinates
   - Ensure internet connectivity

3. **Detection not working**
   - Check image download directory
   - Verify band files exist
   - Review detection thresholds

### Debug Mode

Enable debug logging:
```bash
export LOG_LEVEL=DEBUG
docker-compose up
```

### Performance Issues

1. **Slow queries**: Add database indexes
2. **High memory usage**: Reduce image processing batch size
3. **Disk space**: Implement data retention policy

## 📞 Support

For issues and questions:
1. Check the troubleshooting section
2. Review application logs
3. Create an issue in the repository
4. Contact the development team

## 🔄 Updates

### Updating the Application

1. **Pull latest changes**
   ```bash
   git pull origin main
   ```

2. **Rebuild containers**
   ```bash
   docker-compose build --no-cache
   docker-compose up -d
   ```

3. **Run database migrations** (if any)
   ```bash
   docker-compose exec api python migrate.py
   ```

### Version Management

- Use semantic versioning (e.g., v1.2.3)
- Tag releases in Git
- Maintain changelog
- Test updates in staging environment first