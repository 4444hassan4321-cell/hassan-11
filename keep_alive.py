"""
Keep-alive endpoint for Hassan-Core backend
This endpoint will be called by cron-job.org to prevent the server from sleeping
"""

from fastapi import APIRouter
from datetime import datetime
import psutil
import os

router = APIRouter()

@router.get("/keep-alive")
async def keep_alive():
    """
    Keep-alive endpoint to prevent server from sleeping
    Returns system status and uptime information
    """
    try:
        # Get system information
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        # Get process information
        current_process = psutil.Process(os.getpid())
        process_memory = current_process.memory_info()
        
        uptime = datetime.now().timestamp()
        
        return {
            "status": "alive",
            "message": "Hassan-Core server is running",
            "timestamp": datetime.now().isoformat(),
            "uptime": uptime,
            "system_info": {
                "cpu_percent": cpu_percent,
                "memory_percent": memory.percent,
                "memory_available_gb": round(memory.available / (1024**3), 2),
                "disk_percent": disk.percent,
                "disk_free_gb": round(disk.free / (1024**3), 2)
            },
            "process_info": {
                "memory_mb": round(process_memory.rss / (1024**2), 2),
                "cpu_percent": current_process.cpu_percent()
            }
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Error getting system info: {str(e)}",
            "timestamp": datetime.now().isoformat()
        }

@router.get("/health")
async def health_check():
    """
    Simple health check endpoint
    """
    return {
        "status": "healthy",
        "service": "Hassan-Core",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

@router.get("/ping")
async def ping():
    """
    Simple ping endpoint
    """
    return {"pong": True, "timestamp": datetime.now().isoformat()}

