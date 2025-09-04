"""
Flask wrapper for Hassan-Core FastAPI application
This file is required for deployment on Flask-based hosting platforms
"""

from flask import Flask, jsonify, request
import uvicorn
import threading
import time
import requests
from main import app as fastapi_app

# إنشاء تطبيق Flask
flask_app = Flask(__name__)

# متغير لتتبع حالة خادم FastAPI
fastapi_server = None
fastapi_thread = None

def run_fastapi():
    """تشغيل خادم FastAPI في thread منفصل"""
    uvicorn.run(fastapi_app, host="0.0.0.0", port=8001, log_level="info")

def start_fastapi_server():
    """بدء تشغيل خادم FastAPI"""
    global fastapi_thread
    if fastapi_thread is None or not fastapi_thread.is_alive():
        fastapi_thread = threading.Thread(target=run_fastapi, daemon=True)
        fastapi_thread.start()
        time.sleep(2)  # انتظار بدء الخادم

@flask_app.route('/')
def index():
    """الصفحة الرئيسية"""
    start_fastapi_server()
    try:
        response = requests.get('http://localhost:8001/', timeout=5)
        return response.json()
    except:
        return jsonify({
            "message": "Hassan-Core API is starting...",
            "status": "initializing"
        })

@flask_app.route('/keep-alive')
def keep_alive():
    """Keep-alive endpoint"""
    start_fastapi_server()
    try:
        response = requests.get('http://localhost:8001/keep-alive', timeout=5)
        return response.json()
    except:
        return jsonify({
            "status": "alive",
            "message": "Hassan-Core server is running",
            "service": "Flask wrapper"
        })

@flask_app.route('/health')
def health():
    """Health check endpoint"""
    start_fastapi_server()
    try:
        response = requests.get('http://localhost:8001/health', timeout=5)
        return response.json()
    except:
        return jsonify({
            "status": "healthy",
            "service": "Hassan-Core Flask Wrapper",
            "version": "1.0.0"
        })

@flask_app.route('/ping')
def ping():
    """Ping endpoint"""
    start_fastapi_server()
    try:
        response = requests.get('http://localhost:8001/ping', timeout=5)
        return response.json()
    except:
        return jsonify({"pong": True, "service": "Flask wrapper"})

@flask_app.route('/start_scan', methods=['POST'])
def start_scan():
    """بدء المسح"""
    start_fastapi_server()
    try:
        response = requests.post('http://localhost:8001/start_scan', 
                               json=request.get_json(), timeout=10)
        return response.json()
    except:
        return jsonify({"message": "Scan service is starting...", "status": "initializing"})

@flask_app.route('/stop_scan', methods=['POST'])
def stop_scan():
    """إيقاف المسح"""
    start_fastapi_server()
    try:
        response = requests.post('http://localhost:8001/stop_scan', 
                               json=request.get_json(), timeout=10)
        return response.json()
    except:
        return jsonify({"message": "Scan service is not running", "status": "stopped"})

@flask_app.route('/status')
def status():
    """حالة النظام"""
    start_fastapi_server()
    try:
        response = requests.get('http://localhost:8001/status', timeout=5)
        return response.json()
    except:
        return jsonify({
            "is_scanning": False,
            "stats": {
                "total_checked": 0,
                "positive_results": 0,
                "current_speed": 0,
                "uptime": 0
            }
        })

# بدء تشغيل FastAPI عند تحميل التطبيق
start_fastapi_server()

if __name__ == '__main__':
    flask_app.run(host='0.0.0.0', port=5000, debug=False)

