# 🌐 كيف تحصل على Webhook URL؟

## ❓ ما هو Webhook URL؟

**Webhook URL** = رابط عام يستطيع Telegram الوصول إليه عبر الإنترنت

مثال: `https://your-domain.com/webhook`

---

## 🎯 الخيارات المتاحة

### الخيار 1: Ngrok (للتجربة - مجاني) ⭐ الأسهل

```bash
# 1. تحميل ngrok
# اذهب إلى: https://ngrok.com/download
# حمّل النسخة لـ Windows

# 2. تشغيل ngrok
ngrok.exe http 8443

# 3. سيعطيك رابط مثل:
# https://abc123.ngrok-free.app

# 4. استخدم هذا الرابط كـ Webhook URL
```

**الإيجابيات:**
- ✅ مجاني
- ✅ سريع (دقيقتين)
- ✅ لا يحتاج domain

**السلبيات:**
- ❌ الرابط يتغير كل مرة تشغل ngrok
- ❌ للتجربة فقط (ليس للإنتاج)

---

### الخيار 2: Domain + VPS (للإنتاج) ⭐ الأفضل

#### الخطوات:

**1. شراء Domain:**
```
- Namecheap: $8/سنة
- GoDaddy: $12/سنة
- أو أي موقع آخر
```

**2. شراء VPS (إذا سيرفرك محلي):**
```
- DigitalOcean: $6/شهر
- Vultr: $5/شهر
- Contabo: $4/شهر
```

**3. ربط Domain بـ VPS:**
```
في لوحة تحكم Domain:
A Record: @ → IP السيرفر
A Record: www → IP السيرفر
```

**4. تثبيت SSL Certificate (مجاني):**
```bash
# على السيرفر
certbot --nginx -d your-domain.com
```

**5. Webhook URL الخاص بك:**
```
https://your-domain.com
```

---

### الخيار 3: Cloudflare Tunnel (مجاني + آمن) ⭐ موصى به

```bash
# 1. إنشاء حساب Cloudflare (مجاني)
# اذهب إلى: https://dash.cloudflare.com

# 2. تحميل cloudflared
# https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/

# 3. تشغيل Tunnel
cloudflared tunnel --url http://localhost:8443

# 4. سيعطيك رابط مثل:
# https://abc-123.trycloudflare.com

# 5. استخدمه كـ Webhook URL
```

**الإيجابيات:**
- ✅ مجاني
- ✅ آمن (SSL تلقائي)
- ✅ سريع
- ✅ يعمل مع سيرفر Windows

**السلبيات:**
- ⚠️ الرابط يتغير كل مرة (لكن أطول من ngrok)

---

### الخيار 4: Polling (بدون Webhook) ⚠️

```python
# لا تحتاج Webhook URL أصلاً!
# البوت يسأل Telegram كل ثانية

# في config.py:
USE_WEBHOOK = False
```

**الإيجابيات:**
- ✅ لا يحتاج domain
- ✅ يعمل من أي مكان

**السلبيات:**
- ❌ أبطأ
- ❌ يستهلك موارد أكثر
- ❌ ليس احترافي

---

## 🎯 التوصية لحالتك

### إذا سيرفرك في البيت (Windows):

**استخدم Cloudflare Tunnel** (الأفضل):
```bash
# 1. حمّل cloudflared
# 2. شغّله
cloudflared tunnel --url http://localhost:8443

# 3. خذ الرابط واستخدمه
```

### إذا سيرفرك VPS:

**استخدم Domain + SSL**:
```
1. اشتري domain ($8/سنة)
2. ربطه بالـ IP
3. ثبّت SSL
4. استخدم: https://your-domain.com
```

### إذا للتجربة فقط:

**استخدم Polling**:
```python
USE_WEBHOOK = False
# لا تحتاج أي شيء!
```

---

## 🔧 كيف تضبطه في البوت؟

### في ملف config.py:

```python
# الخيار 1: Webhook
USE_WEBHOOK = True
WEBHOOK_URL = "https://abc123.ngrok-free.app"  # رابطك هنا
WEBHOOK_PORT = 8443

# الخيار 2: Polling (بدون webhook)
USE_WEBHOOK = False
```

---

## 📝 ملخص سريع

| الخيار | السعر | السهولة | للإنتاج؟ |
|--------|-------|---------|----------|
| **Ngrok** | مجاني | ⭐⭐⭐ | ❌ للتجربة |
| **Cloudflare** | مجاني | ⭐⭐⭐ | ✅ نعم |
| **Domain+VPS** | $15/شهر | ⭐⭐ | ✅✅✅ |
| **Polling** | مجاني | ⭐⭐⭐ | ⚠️ يعمل |

---

## 🚀 البداية السريعة

```bash
# 1. حمّل Cloudflare Tunnel
https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/

# 2. شغّله
cloudflared.exe tunnel --url http://localhost:8443

# 3. خذ الرابط الي يطلع:
https://abc-def-ghi.trycloudflare.com

# 4. حطه في config.py:
WEBHOOK_URL = "https://abc-def-ghi.trycloudflare.com"

# 5. شغّل البوت!
```

---

## ❓ الأسئلة الشائعة

**س: الرابط يتغير كل مرة؟**
ج: نعم مع ngrok/cloudflare المجاني. للرابط الثابت، اشتري domain.

**س: ممكن أستخدم IP بدل domain؟**
ج: لا، Telegram يطلب HTTPS (يعني محتاج domain + SSL)

**س: Polling أفضل؟**
ج: لا، Webhook أسرع وأوفر. لكن Polling أسهل للتجربة.

---

## ✅ توصيتي النهائية لك

**استخدم Polling في البداية:**
```python
USE_WEBHOOK = False
```

**بعدين لما تجهز:**
```
1. اشتري domain ($8/سنة)
2. ربطه بسيرفرك
3. فعّل Webhook
```

**أو للتجربة السريعة:**
```
استخدم Cloudflare Tunnel (مجاني + سريع)
```
