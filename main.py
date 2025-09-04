from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import asyncio
import json
import threading
import time
from typing import Dict, List, Optional
import multiprocessing
from datetime import datetime
import os
from dotenv import load_dotenv

from crypto_scanner import CryptoScanner
from telegram_bot import TelegramBot
from keep_alive import router as keep_alive_router
from smart_hunter import SmartHunter

load_dotenv()

app = FastAPI(title="Hassan-Core API", version="1.0.0")

# إضافة keep-alive router
app.include_router(keep_alive_router)

# إعداد CORS للسماح بالوصول من أي مصدر
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# متغيرات عامة لحالة النظام
scanner_instance = None
smart_hunter = SmartHunter()
scanner_thread = None
is_scanning = False
scan_stats = {
    "total_checked": 0,
    "positive_results": 0,
    "start_time": None,
    "current_speed": 0,
    "networks_status": {}
}
positive_results = []
connected_websockets = []

# إعداد بوت التليجرام
TELEGRAM_TOKEN = "8029541103:AAHlydld3wttRR6OwXabPbsRBcHzvXDvYUc"
TELEGRAM_CHAT_ID = "7232069651"
telegram_bot = TelegramBot(TELEGRAM_TOKEN, TELEGRAM_CHAT_ID)

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_text(json.dumps(message))
            except:
                self.disconnect(connection)

manager = ConnectionManager()

@app.get("/")
async def root():
    return {"message": "Hassan-Core API is running", "status": "active"}

@app.get("/status")
async def get_status():
    global is_scanning, scan_stats, positive_results, smart_hunter
    
    return {
        "is_scanning": is_scanning,
        "stats": smart_hunter.scan_stats if smart_hunter else scan_stats,
        "positive_results_count": len(positive_results),
        "uptime": time.time() - (smart_hunter.scan_stats.get("start_time", time.time()) if smart_hunter.scan_stats.get("start_time") else time.time()),
        "networks_status": smart_hunter.get_network_status() if smart_hunter else {},
        "adaptive_settings": smart_hunter.adaptive_settings if smart_hunter else {}
    }

@app.post("/start_scan")
async def start_scan():
    global scanner_instance, scanner_thread, is_scanning, scan_stats, smart_hunter
    
    if is_scanning:
        return JSONResponse(
            status_code=400,
            content={"error": "المسح قيد التشغيل بالفعل"}
        )
    
    try:
        # بدء الصياد الذكي
        smart_hunter.start_hunting()
        
        # بدء المسح في خيط منفصل
        scanner_thread = threading.Thread(target=run_smart_scanner, daemon=True)
        scanner_thread.start()
        
        is_scanning = True
        
        # إرسال إشعار البدء عبر WebSocket
        await manager.broadcast({
            "type": "scan_started",
            "message": "تم بدء عملية المسح الذكي بنجاح",
            "timestamp": datetime.now().isoformat(),
            "hunter_mode": "smart"
        })
        
        return {"message": "تم بدء عملية المسح الذكي بنجاح", "status": "started", "mode": "smart_hunter"}
        
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"خطأ في بدء المسح: {str(e)}"}
        )

@app.post("/stop_scan")
async def stop_scan():
    global scanner_instance, is_scanning, smart_hunter
    
    if not is_scanning:
        return JSONResponse(
            status_code=400,
            content={"error": "لا يوجد مسح قيد التشغيل"}
        )
    
    try:
        # إيقاف الصياد الذكي
        smart_hunter.stop_hunting()
        
        if scanner_instance:
            scanner_instance.stop_scanning()
        
        is_scanning = False
        
        # إرسال إشعار التوقف عبر WebSocket
        await manager.broadcast({
            "type": "scan_stopped",
            "message": "تم إيقاف عملية المسح الذكي",
            "timestamp": datetime.now().isoformat()
        })
        
        return {"message": "تم إيقاف عملية المسح الذكي", "status": "stopped"}
        
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"خطأ في إيقاف المسح: {str(e)}"}
        )

@app.get("/results")
async def get_results():
    global positive_results
    return {"results": positive_results, "count": len(positive_results)}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # إرسال تحديثات دورية للحالة
            await websocket.send_text(json.dumps({
                "type": "status_update",
                "data": {
                    "is_scanning": is_scanning,
                    "stats": scan_stats,
                    "positive_results_count": len(positive_results)
                },
                "timestamp": datetime.now().isoformat()
            }))
            await asyncio.sleep(1)  # تحديث كل ثانية
    except WebSocketDisconnect:
        manager.disconnect(websocket)

def run_smart_scanner():
    """تشغيل الصياد الذكي في خيط منفصل"""
    global smart_hunter, positive_results, is_scanning
    
    async def handle_positive_result(result):
        """معالجة النتائج الإيجابية"""
        positive_results.append({
            "mnemonic": result.mnemonic,
            "private_key": result.private_key,
            "address": result.address,
            "network": result.network,
            "symbol": result.symbol,
            "balance": result.balance,
            "timestamp": result.timestamp,
            "endpoint_used": result.endpoint_used
        })
        
        # إرسال إشعار تليجرام
        await send_telegram_notification({
            "mnemonic": result.mnemonic,
            "private_key": result.private_key,
            "address": result.address,
            "network": result.network,
            "symbol": result.symbol,
            "balance": result.balance
        })
        
        # إرسال إشعار WebSocket
        await manager.broadcast({
            "type": "positive_result",
            "data": {
                "mnemonic": result.mnemonic,
                "private_key": result.private_key,
                "address": result.address,
                "network": result.network,
                "symbol": result.symbol,
                "balance": result.balance,
                "endpoint_used": result.endpoint_used
            },
            "timestamp": datetime.now().isoformat()
        })
    
    try:
        # تشغيل الصياد الذكي
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(smart_hunter.hunt_continuously(handle_positive_result))
    except Exception as e:
        print(f"خطأ في الصياد الذكي: {e}")
        is_scanning = False

def run_scanner():
    """تشغيل الماسح التقليدي في خيط منفصل (احتياطي)"""
    global scanner_instance, scan_stats, positive_results, is_scanning
    
    try:
        while is_scanning and scanner_instance:
            # تشغيل دورة مسح واحدة
            result = scanner_instance.scan_single_wallet()
            
            if result:
                scan_stats["total_checked"] += 1
                
                # إذا كانت النتيجة إيجابية
                if result.get("balance", 0) > 0:
                    scan_stats["positive_results"] += 1
                    positive_results.append(result)
                    
                    # إرسال إشعار تليجرام
                    asyncio.create_task(send_telegram_notification(result))
                    
                    # إرسال إشعار WebSocket
                    asyncio.create_task(manager.broadcast({
                        "type": "positive_result",
                        "data": result,
                        "timestamp": datetime.now().isoformat()
                    }))
                
                # تحديث السرعة
                if scan_stats["start_time"]:
                    elapsed = time.time() - scan_stats["start_time"]
                    scan_stats["current_speed"] = scan_stats["total_checked"] / elapsed if elapsed > 0 else 0
            
            # توقف قصير لتجنب الحمل الزائد
            time.sleep(0.1)
            
    except Exception as e:
        print(f"خطأ في الماسح: {e}")
        is_scanning = False

async def send_telegram_notification(result):
    """إرسال إشعار تليجرام للنتائج الإيجابية"""
    try:
        # استخدام الطريقة المحسنة لإرسال النتائج الإيجابية
        await telegram_bot.send_positive_result(result)
    except Exception as e:
        print(f"خطأ في إرسال إشعار التليجرام: {e}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

