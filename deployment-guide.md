# دليل النشر الشامل - Hassan-Core

🚀 **دليل خطوة بخطوة لنشر مشروع Hassan-Core على المنصات المجانية**

## 📋 المتطلبات المسبقة

- حساب GitHub
- حساب Render (للواجهة الخلفية)
- حساب Vercel (للواجهة الأمامية)
- بوت تليجرام مُعد مسبقاً

## 🔧 الإعداد الأولي

### 1. رفع المشروع إلى GitHub

```bash
# إنشاء مستودع جديد
git init
git add .
git commit -m "Initial commit - Hassan-Core"
git branch -M main
git remote add origin https://github.com/yourusername/hassan-core.git
git push -u origin main
```

### 2. إعداد متغيرات البيئة

أنشئ ملف `.env` في الجذر:
```env
TELEGRAM_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id
ENVIRONMENT=production
```

## 🖥️ نشر الواجهة الخلفية على Render

### الخطوة 1: إنشاء خدمة جديدة

1. اذهب إلى [Render.com](https://render.com)
2. انقر على "New +" → "Web Service"
3. اربط حساب GitHub واختر مستودع hassan-core

### الخطوة 2: إعداد الخدمة

**إعدادات أساسية:**
- **Name**: `hassan-core-backend`
- **Environment**: `Python 3`
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `python app.py`

**إعدادات متقدمة:**
- **Port**: `5000`
- **Health Check Path**: `/health`
- **Auto-Deploy**: `Yes`

### الخطوة 3: متغيرات البيئة

أضف المتغيرات التالية في قسم Environment Variables:

```
TELEGRAM_TOKEN = your_telegram_bot_token
TELEGRAM_CHAT_ID = your_telegram_chat_id
ENVIRONMENT = production
PYTHONPATH = /opt/render/project/src
```

### الخطوة 4: النشر

1. انقر على "Create Web Service"
2. انتظر اكتمال عملية البناء (5-10 دقائق)
3. ستحصل على رابط مثل: `https://hassan-core-backend.onrender.com`

## 🌐 نشر الواجهة الأمامية على Vercel

### الخطوة 1: إعداد المشروع

أنشئ ملف `vercel.json` في الجذر:
```json
{
  "version": 2,
  "builds": [
    {
      "src": "package.json",
      "use": "@vercel/static-build",
      "config": {
        "distDir": "out"
      }
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "/index.html"
    }
  ]
}
```

### الخطوة 2: تحديث package.json

أضف سكريبت البناء:
```json
{
  "scripts": {
    "build": "next build && next export",
    "vercel-build": "next build && next export"
  }
}
```

### الخطوة 3: إعداد Next.js للتصدير

أنشئ ملف `next.config.js`:
```javascript
/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  swcMinify: true,
  trailingSlash: true,
  images: {
    unoptimized: true
  },
  env: {
    BACKEND_URL: process.env.BACKEND_URL || 'https://hassan-core-backend.onrender.com'
  }
}

module.exports = nextConfig
```

### الخطوة 4: النشر على Vercel

1. اذهب إلى [Vercel.com](https://vercel.com)
2. انقر على "New Project"
3. استورد مستودع hassan-core من GitHub
4. اختر "Next.js" كإطار العمل
5. أضف متغير البيئة:
   - `BACKEND_URL`: `https://hassan-core-backend.onrender.com`
6. انقر على "Deploy"

## 🔗 ربط الواجهة الأمامية بالخلفية

### تحديث عناوين API

في ملفات React، استخدم:
```javascript
const API_BASE_URL = process.env.NEXT_PUBLIC_BACKEND_URL || 'https://hassan-core-backend.onrender.com';

// مثال على الاستخدام
const response = await fetch(`${API_BASE_URL}/status`);
```

### إعداد CORS

تأكد من أن الواجهة الخلفية تسمح بطلبات من نطاق Vercel:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # أو حدد نطاق Vercel المحدد
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 🧪 اختبار النشر

### اختبار الواجهة الخلفية

```bash
# اختبار الحالة
curl https://hassan-core-backend.onrender.com/health

# اختبار بدء المسح
curl -X POST https://hassan-core-backend.onrender.com/start_scan

# اختبار الحالة
curl https://hassan-core-backend.onrender.com/status
```

### اختبار الواجهة الأمامية

1. افتح الرابط الذي حصلت عليه من Vercel
2. تحقق من تحميل الصفحة بشكل صحيح
3. اختبر الاتصال بالواجهة الخلفية
4. تحقق من عمل الأنيميشن والمؤثرات البصرية

## 🔧 استكشاف الأخطاء

### مشاكل شائعة في Render

**خطأ: "Build failed"**
```bash
# تحقق من requirements.txt
pip freeze > requirements.txt

# تحقق من إصدار Python
echo "python-3.11.0" > runtime.txt
```

**خطأ: "Port binding"**
```python
# تأكد من استخدام PORT من البيئة
import os
port = int(os.environ.get("PORT", 5000))
app.run(host="0.0.0.0", port=port)
```

### مشاكل شائعة في Vercel

**خطأ: "Build failed"**
```bash
# تحقق من package.json
npm install
npm run build

# تحقق من next.config.js
```

**خطأ: "API calls failing"**
```javascript
// تحقق من CORS والـ URL
const API_URL = process.env.NEXT_PUBLIC_BACKEND_URL;
console.log('API URL:', API_URL);
```

## 📊 مراقبة الأداء

### Render Monitoring

1. اذهب إلى Dashboard → hassan-core-backend
2. راقب CPU وMemory Usage
3. تحقق من Logs للأخطاء

### Vercel Analytics

1. فعل Analytics في إعدادات المشروع
2. راقب Page Views وPerformance
3. تحقق من Function Logs

## 🔄 التحديثات التلقائية

### إعداد GitHub Actions

أنشئ `.github/workflows/deploy.yml`:
```yaml
name: Deploy Hassan-Core

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    
    - name: Setup Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    
    - name: Run tests
      run: |
        python test_telegram.py
```

## 🚀 تحسينات الإنتاج

### تحسين الأداء

```python
# إضافة caching
from functools import lru_cache

@lru_cache(maxsize=1000)
def get_network_status():
    # كود الحصول على حالة الشبكة
    pass
```

### تحسين الأمان

```python
# إضافة rate limiting
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/start_scan")
@limiter.limit("5/minute")
async def start_scan(request: Request):
    # كود بدء المسح
    pass
```

## 📱 إعداد النطاق المخصص (اختياري)

### Render Custom Domain

1. اذهب إلى Settings → Custom Domains
2. أضف نطاقك المخصص
3. أضف CNAME record في DNS:
   ```
   api.yourdomain.com → hassan-core-backend.onrender.com
   ```

### Vercel Custom Domain

1. اذهب إلى Project Settings → Domains
2. أضف نطاقك المخصص
3. أضف CNAME record في DNS:
   ```
   www.yourdomain.com → cname.vercel-dns.com
   ```

## 🎯 الخلاصة

بعد اتباع هذا الدليل، ستحصل على:

✅ **واجهة خلفية منشورة**: `https://hassan-core-backend.onrender.com`
✅ **واجهة أمامية منشورة**: `https://hassan-core.vercel.app`
✅ **إشعارات تليجرام فعالة**
✅ **تحديثات تلقائية عند رفع الكود**
✅ **مراقبة الأداء والأخطاء**

---

🎖️ **Hassan-Core - السيادة الرقمية الفاخرة في الإنتاج!**

