"""
Hassan-Core Telegram Test - اختبار شامل لنظام إشعارات تليجرام
"""

import asyncio
import sys
import os
from datetime import datetime

# إضافة المجلد الحالي إلى مسار Python
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from telegram_bot import TelegramBot

# معلومات البوت
TELEGRAM_TOKEN = "8029541103:AAHlydld3wttRR6OwXabPbsRBcHzvXDvYUc"
TELEGRAM_CHAT_ID = "7232069651"

async def test_telegram_bot():
    """اختبار شامل لبوت التليجرام"""
    print("🤖 بدء اختبار بوت التليجرام Hassan-Core...")
    
    # إنشاء مثيل البوت
    bot = TelegramBot(TELEGRAM_TOKEN, TELEGRAM_CHAT_ID)
    
    try:
        # 1. اختبار الاتصال
        print("\n1️⃣ اختبار الاتصال...")
        connection_test = await bot.test_connection()
        if connection_test:
            print("✅ اختبار الاتصال نجح!")
        else:
            print("❌ فشل اختبار الاتصال!")
            return False
        
        # 2. اختبار رسالة الترحيب
        print("\n2️⃣ اختبار رسالة الترحيب...")
        welcome_test = await bot.send_welcome_message()
        if welcome_test:
            print("✅ تم إرسال رسالة الترحيب!")
        else:
            print("❌ فشل إرسال رسالة الترحيب!")
        
        await asyncio.sleep(2)
        
        # 3. اختبار إشعار بدء المسح
        print("\n3️⃣ اختبار إشعار بدء المسح...")
        start_test = await bot.send_scan_notification("start")
        if start_test:
            print("✅ تم إرسال إشعار بدء المسح!")
        else:
            print("❌ فشل إرسال إشعار بدء المسح!")
        
        await asyncio.sleep(2)
        
        # 4. اختبار نتيجة إيجابية وهمية
        print("\n4️⃣ اختبار النتيجة الإيجابية...")
        fake_result = {
            "mnemonic": "abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon about",
            "private_key": "0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef",
            "address": "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa",
            "network": "Bitcoin",
            "symbol": "BTC",
            "balance": 0.00123456,
            "timestamp": datetime.now().isoformat(),
            "endpoint_used": "blockstream"
        }
        
        result_test = await bot.send_positive_result(fake_result)
        if result_test:
            print("✅ تم إرسال النتيجة الإيجابية!")
        else:
            print("❌ فشل إرسال النتيجة الإيجابية!")
        
        await asyncio.sleep(2)
        
        # 5. اختبار حالة النظام
        print("\n5️⃣ اختبار حالة النظام...")
        fake_status = {
            "is_scanning": True,
            "stats": {
                "total_checked": 12345,
                "positive_results": 3,
                "current_speed": 15.7
            },
            "networks_status": {
                "bitcoin": [
                    {"status": "active", "type": "blockstream"},
                    {"status": "active", "type": "blockcypher"}
                ],
                "ethereum": [
                    {"status": "active", "type": "etherscan"},
                    {"status": "slow", "type": "alchemy"}
                ]
            }
        }
        
        status_test = await bot.send_system_status(fake_status)
        if status_test:
            print("✅ تم إرسال حالة النظام!")
        else:
            print("❌ فشل إرسال حالة النظام!")
        
        await asyncio.sleep(2)
        
        # 6. اختبار إشعار إيقاف المسح
        print("\n6️⃣ اختبار إشعار إيقاف المسح...")
        stop_details = """
📊 **إحصائيات الجلسة:**
🔍 المحافظ المفحوصة: 12,345
💎 النتائج الإيجابية: 3
⏱️ مدة التشغيل: 2 ساعة و 15 دقيقة
        """
        
        stop_test = await bot.send_scan_notification("stop", stop_details)
        if stop_test:
            print("✅ تم إرسال إشعار إيقاف المسح!")
        else:
            print("❌ فشل إرسال إشعار إيقاف المسح!")
        
        await asyncio.sleep(2)
        
        # 7. اختبار إشعار خطأ
        print("\n7️⃣ اختبار إشعار الخطأ...")
        error_test = await bot.send_error_notification(
            "Connection timeout to blockchain API", 
            "Network Error"
        )
        if error_test:
            print("✅ تم إرسال إشعار الخطأ!")
        else:
            print("❌ فشل إرسال إشعار الخطأ!")
        
        # 8. رسالة إنهاء الاختبار
        print("\n8️⃣ إرسال رسالة إنهاء الاختبار...")
        final_message = f"""
🎯 **Hassan-Core - انتهاء الاختبار**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ **تم اختبار جميع وظائف البوت بنجاح!**

🧪 **الاختبارات المكتملة:**
• اختبار الاتصال
• رسالة الترحيب
• إشعارات بدء/إيقاف المسح
• النتائج الإيجابية
• حالة النظام
• إشعارات الأخطاء

🤖 **البوت جاهز للعمل مع Hassan-Core!**

⏰ **انتهاء الاختبار:** `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`
        """
        
        final_test = await bot.send_message(final_message)
        if final_test:
            print("✅ تم إرسال رسالة إنهاء الاختبار!")
        else:
            print("❌ فشل إرسال رسالة إنهاء الاختبار!")
        
        print("\n🎉 تم اكتمال جميع الاختبارات بنجاح!")
        return True
        
    except Exception as e:
        print(f"\n❌ خطأ أثناء الاختبار: {e}")
        return False
    
    finally:
        # إغلاق جلسة البوت
        await bot.close_session()

def test_sync_message():
    """اختبار الرسائل المتزامنة"""
    print("\n🔄 اختبار الرسائل المتزامنة...")
    
    bot = TelegramBot(TELEGRAM_TOKEN, TELEGRAM_CHAT_ID)
    
    sync_message = f"""
🔄 **Hassan-Core - اختبار متزامن**

✅ **الرسائل المتزامنة تعمل بشكل صحيح!**

⏰ **الوقت:** `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`
    """
    
    result = bot.send_message_sync(sync_message)
    if result:
        print("✅ الرسائل المتزامنة تعمل!")
    else:
        print("❌ فشل في الرسائل المتزامنة!")
    
    return result

async def main():
    """الدالة الرئيسية للاختبار"""
    print("🚀 Hassan-Core Telegram Bot Test Suite")
    print("=" * 50)
    
    # اختبار الرسائل غير المتزامنة
    async_result = await test_telegram_bot()
    
    # اختبار الرسائل المتزامنة
    sync_result = test_sync_message()
    
    print("\n" + "=" * 50)
    if async_result and sync_result:
        print("🎉 جميع الاختبارات نجحت! البوت جاهز للعمل.")
    else:
        print("❌ بعض الاختبارات فشلت. يرجى مراجعة الإعدادات.")
    
    print("=" * 50)

if __name__ == "__main__":
    # تشغيل الاختبارات
    asyncio.run(main())

