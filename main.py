"""
AutoSniper - AI Agent for Sniping Undervalued Cars on PakWheels
Main FastAPI application with background monitoring
"""

import asyncio
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from dotenv import load_dotenv
import uvicorn

from src.database import init_db
from src.monitor import CarMonitor
from src.config import Config
from src.config_manager import config_manager

# Load environment variables
load_dotenv()

# Global monitor instance
monitor = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    global monitor
    
    # Initialize database
    await init_db()
    
    # Start the monitoring system
    monitor = CarMonitor()
    asyncio.create_task(monitor.start_monitoring())
    
    yield
    
    # Cleanup
    if monitor:
        await monitor.stop_monitoring()

app = FastAPI(
    title="AutoSniper",
    description="AI Agent for Sniping Undervalued Cars on PakWheels",
    version="1.0.0",
    lifespan=lifespan
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def root():
    return FileResponse("static/index.html")

@app.get("/api/status")
async def api_status():
    return {
        "message": "AutoSniper is running!",
        "status": "monitoring",
        "monitored_models": config_manager.get_monitored_models(),
        "price_threshold": config_manager.get_price_threshold(),
        "scraping_interval": config_manager.get_scraping_interval()
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "monitor_active": monitor is not None}

@app.post("/trigger-scan")
async def trigger_scan(background_tasks: BackgroundTasks):
    """Manually trigger a car scan"""
    if monitor:
        background_tasks.add_task(monitor.scan_cars)
        return {"message": "Scan triggered successfully"}
    return {"message": "Monitor not initialized"}

@app.get("/api/config")
async def get_config():
    """Get current configuration"""
    return config_manager.get_config()

@app.post("/api/config")
async def update_config(config_data: dict):
    """Update configuration"""
    try:
        updated_config = config_manager.update_config(config_data)
        return {
            "message": "Configuration updated successfully",
            "config": updated_config
        }
    except ValueError as e:
        return {"error": str(e), "status": 400}
    except Exception as e:
        return {"error": f"Failed to update configuration: {str(e)}", "status": 500}

@app.post("/api/config/reset")
async def reset_config():
    """Reset configuration to defaults"""
    try:
        default_config = config_manager.reset_to_defaults()
        return {
            "message": "Configuration reset to defaults",
            "config": default_config
        }
    except Exception as e:
        return {"error": f"Failed to reset configuration: {str(e)}", "status": 500}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
