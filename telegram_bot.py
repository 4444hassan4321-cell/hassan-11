"""
Hassan-Core Telegram Bot - نظام إشعارات تليجرام المتقدم
يدعم الإشعارات الفورية والتنسيق المتقدم والرسائل التفاعلية
"""

import aiohttp
import asyncio
import json
import requests
from typing import Optional, Dict, Any
from datetime import datetime
import logging

# إعداد نظام السجلات
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TelegramBot:
    def __init__(self, token: str, chat_id: str):
        self.token = token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{token}"
        self.session = None
        
    async def _get_session(self):
        """الحصول على جلسة aiohttp"""
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession()
        return self.session
    
    async def close_session(self):
        """إغلاق جلسة aiohttp"""
        if self.session and not self.session.closed:
            await self.session.close()
    
    async def send_message(self, text: str, parse_mode: str = "Markdown", disable_web_page_preview: bool = True) -> bool:
        """إرسال رسالة إلى التليجرام"""
        try:
            session = await self._get_session()
            url = f"{self.base_url}/sendMessage"
            
            payload = {
                "chat_id": self.chat_id,
                "text": text,
                "parse_mode": parse_mode,
                "disable_web_page_preview": disable_web_page_preview
            }
            
            async with session.post(url, json=payload, timeout=15) as response:
                if response.status == 200:
                    result = await response.json()
                    return result.get("ok", False)
                else:
                    logger.error(f"خطأ في إرسال رسالة التليجرام: {response.status}")
                    return False
                        
        except Exception as e:
            logger.error(f"خطأ في إرسال رسالة التليجرام: {e}")
            return False
    
    async def send_positive_result(self, result: Dict[str, Any]) -> bool:
        """إرسال نتيجة إيجابية مُنسقة بشكل فاخر"""
        try:
            # تحديد نوع الشبكة والرمز
            network = result.get('network', 'Unknown')
            symbol = result.get('symbol', 'Unknown')
            balance = result.get('balance', 0)
            address = result.get('address', 'N/A')
            private_key = result.get('private_key', 'N/A')
            mnemonic = result.get('mnemonic', 'N/A')
            endpoint_used = result.get('endpoint_used', 'Unknown')
            
            # تنسيق الوقت
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # رسالة فاخرة مع تنسيق متقدم
            message = f"""
🎯 **HASSAN-CORE - اكتشاف ذهبي!** 🎯
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💎 **المحفظة النشطة المكتشفة:**

💰 **الرصيد:** `{balance:.8f} {symbol}`
🌐 **الشبكة:** `{network}`
🔗 **نقطة الاتصال:** `{endpoint_used}`

📍 **العنوان:**
```
{address}
```

🔑 **المفتاح الخاص:**
```
{private_key}
```

📝 **عبارة الاسترداد:**
```
{mnemonic}
```

⏰ **وقت الاكتشاف:** `{timestamp}`

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🚀 **Hassan-Core Smart Hunter System**
🎖️ **السيادة الرقمية الفاخرة**
            """
            
            # إرسال الرسالة الأساسية
            success = await self.send_message(message)
            
            # إرسال رسالة تأكيد إضافية
            if success:
                confirmation_message = f"""
✨ **تم حفظ البيانات بنجاح!**

🎉 تهانينا! تم اكتشاف محفظة نشطة تحتوي على `{balance:.8f} {symbol}`

⚡ **الصياد الذكي يواصل البحث...**
🔍 **البحث عن المزيد من الكنوز الرقمية...**
                """
                await asyncio.sleep(2)  # توقف قصير
                await self.send_message(confirmation_message)
            
            return success
            
        except Exception as e:
            logger.error(f"خطأ في إرسال النتيجة الإيجابية: {e}")
            return False
    
    async def send_system_status(self, status_data: Dict[str, Any]) -> bool:
        """إرسال حالة النظام"""
        try:
            is_scanning = status_data.get('is_scanning', False)
            stats = status_data.get('stats', {})
            networks_status = status_data.get('networks_status', {})
            
            # تحديد حالة النظام
            status_icon = "🟢" if is_scanning else "🔴"
            status_text = "نشط - يعمل" if is_scanning else "متوقف"
            
            # إحصائيات المسح
            total_checked = stats.get('total_checked', 0)
            positive_results = stats.get('positive_results', 0)
            current_speed = stats.get('current_speed', 0)
            
            # تنسيق حالة الشبكات
            network_status_text = ""
            for network, endpoints in networks_status.items():
                active_endpoints = sum(1 for ep in endpoints if ep.get('status') == 'active')
                total_endpoints = len(endpoints)
                network_status_text += f"🌐 {network}: {active_endpoints}/{total_endpoints} نشط\n"
            
            message = f"""
📊 **Hassan-Core - تقرير الحالة**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

{status_icon} **حالة النظام:** `{status_text}`

📈 **إحصائيات المسح:**
🔍 المحافظ المفحوصة: `{total_checked:,}`
💎 النتائج الإيجابية: `{positive_results}`
⚡ السرعة الحالية: `{current_speed:.2f} محفظة/ثانية`

🌐 **حالة الشبكات:**
{network_status_text}

⏰ **الوقت:** `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎯 **الصياد الذكي في العمل**
            """
            
            return await self.send_message(message)
            
        except Exception as e:
            logger.error(f"خطأ في إرسال حالة النظام: {e}")
            return False
    
    async def send_scan_notification(self, action: str, details: str = "") -> bool:
        """إرسال إشعار بدء/إيقاف المسح"""
        try:
            if action == "start":
                message = f"""
🚀 **Hassan-Core - بدء العملية!**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ **تم تفعيل الصياد الذكي بنجاح!**

🎯 **المهمة:** البحث عن المحافظ النشطة
🔍 **الوضع:** الصيد الذكي المتقدم
⚡ **التقنية:** التبديل التلقائي بين نقاط الاتصال

🌐 **الشبكات المدعومة:**
• Bitcoin (BTC)
• Ethereum (ETH) 
• Binance Smart Chain (BNB)
• Polygon (MATIC)
• Solana (SOL)
• Litecoin (LTC)
• Dogecoin (DOGE)
• Tron (TRX)

⏰ **بدء العملية:** `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`

🎖️ **السيادة الرقمية في العمل...**
                """
            elif action == "stop":
                message = f"""
⏹️ **Hassan-Core - إيقاف العملية**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🛑 **تم إيقاف الصياد الذكي**

{details}

⏰ **وقت الإيقاف:** `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`

💤 **النظام في وضع الاستعداد...**
                """
            else:
                message = f"""
ℹ️ **Hassan-Core - إشعار النظام**

{details}

⏰ `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`
                """
            
            return await self.send_message(message)
            
        except Exception as e:
            logger.error(f"خطأ في إرسال إشعار المسح: {e}")
            return False
    
    async def send_error_notification(self, error_message: str, error_type: str = "general") -> bool:
        """إرسال إشعار خطأ"""
        try:
            message = f"""
❌ **Hassan-Core - تنبيه خطأ**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🚨 **نوع الخطأ:** `{error_type}`

📝 **تفاصيل الخطأ:**
```
{error_message}
```

⏰ **الوقت:** `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`

🔧 **النظام يحاول الإصلاح التلقائي...**
            """
            
            return await self.send_message(message)
            
        except Exception as e:
            logger.error(f"خطأ في إرسال إشعار الخطأ: {e}")
            return False
    
    def send_message_sync(self, text: str, parse_mode: str = "Markdown") -> bool:
        """إرسال رسالة بشكل متزامن"""
        try:
            url = f"{self.base_url}/sendMessage"
            
            payload = {
                "chat_id": self.chat_id,
                "text": text,
                "parse_mode": parse_mode,
                "disable_web_page_preview": True
            }
            
            response = requests.post(url, json=payload, timeout=15)
            
            if response.status_code == 200:
                result = response.json()
                return result.get("ok", False)
            else:
                logger.error(f"خطأ في إرسال رسالة التليجرام: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"خطأ في إرسال رسالة التليجرام: {e}")
            return False
    
    async def test_connection(self) -> bool:
        """اختبار الاتصال مع بوت التليجرام"""
        try:
            session = await self._get_session()
            url = f"{self.base_url}/getMe"
            
            async with session.get(url, timeout=10) as response:
                if response.status == 200:
                    result = await response.json()
                    if result.get("ok"):
                        bot_info = result.get("result", {})
                        bot_name = bot_info.get('first_name', 'Unknown')
                        bot_username = bot_info.get('username', 'Unknown')
                        
                        logger.info(f"اتصال ناجح مع البوت: {bot_name} (@{bot_username})")
                        
                        # إرسال رسالة اختبار
                        test_message = f"""
🤖 **Hassan-Core Bot - اختبار الاتصال**

✅ **الاتصال ناجح!**
🤖 **اسم البوت:** `{bot_name}`
🔗 **معرف البوت:** `@{bot_username}`

⏰ **الوقت:** `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`

🎯 **البوت جاهز لاستقبال الإشعارات!**
                        """
                        
                        await self.send_message(test_message)
                        return True
                
                logger.error(f"فشل في الاتصال مع البوت: {response.status}")
                return False
                    
        except Exception as e:
            logger.error(f"خطأ في اختبار اتصال البوت: {e}")
            return False
    
    async def send_welcome_message(self) -> bool:
        """إرسال رسالة ترحيب عند بدء النظام"""
        try:
            message = f"""
🎉 **مرحباً بك في Hassan-Core!**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🚀 **النظام الآن جاهز للعمل!**

🎯 **المميزات المتاحة:**
• 🔍 الصياد الذكي المتقدم
• 🌐 دعم 8+ شبكات رقمية
• ⚡ التبديل التلقائي بين نقاط الاتصال
• 📊 إحصائيات مباشرة
• 🎨 واجهة فاخرة مع مؤثرات بصرية

🎖️ **السيادة الرقمية الفاخرة**
💎 **Hassan-Core - حيث تلتقي التقنية بالفخامة**

⏰ **تم التفعيل:** `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`
            """
            
            return await self.send_message(message)
            
        except Exception as e:
            logger.error(f"خطأ في إرسال رسالة الترحيب: {e}")
            return False

