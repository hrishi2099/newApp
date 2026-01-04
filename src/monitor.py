#!/usr/bin/env python3
"""
Simple monitoring script for the Land Disturbance Detection system.
Checks system health and sends alerts if issues are detected.
"""

import requests
import time
import logging
from datetime import datetime
from config import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SystemMonitor:
    def __init__(self, api_url="http://localhost:8000"):
        self.api_url = api_url
        self.last_check = None
        self.consecutive_failures = 0
        
    def check_health(self):
        """Check if the API is responding."""
        try:
            response = requests.get(f"{self.api_url}/health", timeout=10)
            if response.status_code == 200:
                self.consecutive_failures = 0
                return True, "System healthy"
            else:
                self.consecutive_failures += 1
                return False, f"HTTP {response.status_code}"
        except requests.exceptions.RequestException as e:
            self.consecutive_failures += 1
            return False, str(e)
    
    def check_data_freshness(self):
        """Check if we have recent detections."""
        try:
            response = requests.get(f"{self.api_url}/stats", timeout=10)
            if response.status_code == 200:
                stats = response.json()
                return True, stats
            else:
                return False, f"HTTP {response.status_code}"
        except requests.exceptions.RequestException as e:
            return False, str(e)
    
    def run_checks(self):
        """Run all monitoring checks."""
        timestamp = datetime.now().isoformat()
        logger.info(f"Running health checks at {timestamp}")
        
        # Check API health
        health_ok, health_msg = self.check_health()
        if health_ok:
            logger.info(f"✓ API Health: {health_msg}")
        else:
            logger.error(f"✗ API Health: {health_msg}")
            
        # Check data freshness
        data_ok, data_result = self.check_data_freshness()
        if data_ok:
            stats = data_result
            logger.info(f"✓ Data Stats: {stats['total_roads']} roads, {stats['total_holes']} holes")
        else:
            logger.error(f"✗ Data Check: {data_result}")
        
        # Alert on consecutive failures
        if self.consecutive_failures >= 3:
            logger.critical(f"🚨 ALERT: {self.consecutive_failures} consecutive failures!")
            # Here you could add email/SMS alerts
        
        return health_ok and data_ok
    
    def monitor_loop(self, interval=300):  # 5 minutes
        """Run monitoring in a loop."""
        logger.info(f"Starting monitoring loop (interval: {interval}s)")
        
        while True:
            try:
                self.run_checks()
                time.sleep(interval)
            except KeyboardInterrupt:
                logger.info("Monitoring stopped by user")
                break
            except Exception as e:
                logger.error(f"Monitoring error: {e}")
                time.sleep(60)  # Wait 1 minute on error

if __name__ == "__main__":
    monitor = SystemMonitor()
    
    # Run once or in loop
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--loop":
        monitor.monitor_loop()
    else:
        success = monitor.run_checks()
        sys.exit(0 if success else 1)