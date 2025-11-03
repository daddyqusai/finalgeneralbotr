"""
⚙️ ملف الإعدادات - GeneralBot Enterprise Edition
"""

# ===== إعدادات البوت الأساسية =====
BOT_TOKEN = "8271875953:AAGMx_Y0EGMd9RZAiw68FNc8i9EGW6VPHE4"

# ===== القروب VIP =====
VIP_GROUP_ID = -1001234567890  # 👈 غيّر هذا لمعرف قروبك

# ===== قناة الإشعارات =====
NOTIFICATION_CHANNEL_ID = -1001234567890  # 👈 غيّر هذا لمعرف قناتك

# ===== المشرفين =====
ADMIN_IDS = [
    123456789,  # 👈 ضع معرفك هنا
]

# ===== Webhook أو Polling =====
# True = Webhook (أسرع، يحتاج domain)
# False = Polling (أسهل، لا يحتاج domain)
USE_WEBHOOK = False  # 👈 غيّر لـ True عندما يكون عندك domain

# إعدادات Webhook (فقط إذا USE_WEBHOOK = True)
WEBHOOK_URL = "https://your-domain.com"  # 👈 ضع رابطك هنا
WEBHOOK_PORT = 8443
WEBHOOK_PATH = f"/webhook/{BOT_TOKEN}"

# ===== قاعدة البيانات =====
# PostgreSQL (احترافي - للضغط العالي)
USE_POSTGRESQL = False  # 👈 True للـ PostgreSQL, False للـ SQLite

# إعدادات PostgreSQL (فقط إذا USE_POSTGRESQL = True)
POSTGRES_HOST = "localhost"
POSTGRES_PORT = 5432
POSTGRES_DB = "generalbot"
POSTGRES_USER = "botuser"
POSTGRES_PASSWORD = "strong_password_123"  # 👈 غيّر كلمة المرور

# ===== Redis Cache =====
# True = استخدام Redis (أسرع 10x)
# False = بدون cache (أبسط)
USE_REDIS = False  # 👈 True للأداء الأفضل

# إعدادات Redis (فقط إذا USE_REDIS = True)
REDIS_HOST = "localhost"
REDIS_PORT = 6379
REDIS_PASSWORD = None  # أو كلمة المرور إذا فيه

# ===== Payment Queue =====
# True = معالجة منظمة (للضغط العالي)
# False = معالجة مباشرة (للاستخدام العادي)
USE_QUEUE = False  # 👈 True عند > 500 user/hour

# إعدادات Queue
QUEUE_BATCH_SIZE = 50  # عدد الطلبات في الدفعة
QUEUE_DELAY = 0.5  # التأخير بين الدفعات (ثواني)

# ===== مبلغ الاشتراك =====
SUBSCRIPTION_AMOUNT = 100.0  # USDT
SUBSCRIPTION_DAYS = 30  # أيام

# ===== الشبكات المدعومة =====
SUPPORTED_NETWORKS = ["BEP20", "ERC20", "TRC20"]

# ===== رسائل البوت =====
WELCOME_MESSAGE = """
🎉 **مرحباً بك في البوت!**

للاشتراك في القروب VIP:
💰 المبلغ: {amount} USDT
⏰ المدة: {days} يوم

اضغط /start للبدء
"""

# ===== الوضع =====
DEBUG = True  # 👈 False في الإنتاج
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR

# ===== التحقق من الإعدادات =====
def validate_config():
    """التحقق من صحة الإعدادات"""
    errors = []
    
    if not BOT_TOKEN or BOT_TOKEN == "YOUR_BOT_TOKEN":
        errors.append("❌ BOT_TOKEN غير مضبوط!")
    
    if VIP_GROUP_ID == -1001234567890:
        errors.append("⚠️ VIP_GROUP_ID لم يتم تغييره (استخدم معرف قروبك)")
    
    if NOTIFICATION_CHANNEL_ID == -1001234567890:
        errors.append("⚠️ NOTIFICATION_CHANNEL_ID لم يتم تغييره")
    
    if 123456789 in ADMIN_IDS:
        errors.append("⚠️ ADMIN_IDS لم يتم تغييره (ضع معرفك)")
    
    if USE_WEBHOOK and WEBHOOK_URL == "https://your-domain.com":
        errors.append("❌ WEBHOOK_URL لم يتم تغييره!")
    
    if USE_POSTGRESQL and POSTGRES_PASSWORD == "strong_password_123":
        errors.append("⚠️ يُنصح بتغيير POSTGRES_PASSWORD")
    
    return errors

# ===== معلومات النظام =====
SYSTEM_INFO = f"""
🤖 GeneralBot Enterprise Edition

📊 الإعدادات الحالية:
  • Webhook: {'✅ مفعّل' if USE_WEBHOOK else '❌ معطّل (Polling)'}
  • PostgreSQL: {'✅ مفعّل' if USE_POSTGRESQL else '❌ معطّل (SQLite)'}
  • Redis Cache: {'✅ مفعّل' if USE_REDIS else '❌ معطّل'}
  • Payment Queue: {'✅ مفعّل' if USE_QUEUE else '❌ معطّل'}
  • Debug Mode: {'✅ مفعّل' if DEBUG else '❌ معطّل'}

📈 الأداء المتوقع:
  • السعة: {'1000+ user/hour' if (USE_POSTGRESQL and USE_REDIS and USE_QUEUE) else '100-500 user/hour' if USE_QUEUE else '50-100 user/hour'}
  • السرعة: {'ممتازة (50ms)' if USE_REDIS else 'جيدة (200ms)'}
"""

if __name__ == "__main__":
    print(SYSTEM_INFO)
    errors = validate_config()
    if errors:
        print("\n⚠️ تحذيرات:")
        for error in errors:
            print(f"  {error}")
    else:
        print("\n✅ جميع الإعدادات صحيحة!")
