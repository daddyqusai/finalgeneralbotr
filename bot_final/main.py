"""
🤖 GeneralBot - Enterprise Edition
نظام موحّد يدعم SQLite/PostgreSQL + Redis + Queue + Webhook/Polling
"""

import asyncio
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

# الإعدادات
from config import *
from database import db

# الإعداد
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=getattr(logging, LOG_LEVEL)
)
logger = logging.getLogger(__name__)

# ===== الدوال الأساسية =====

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """أمر /start"""
    user_id = update.effective_user.id
    db.add_user(user_id, update.effective_user.first_name)
    
    await update.message.reply_text(
        WELCOME_MESSAGE.format(amount=SUBSCRIPTION_AMOUNT, days=SUBSCRIPTION_DAYS),
        parse_mode='Markdown'
    )

async def admin_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """إحصائيات للمشرفين"""
    user_id = update.effective_user.id
    
    if user_id not in ADMIN_IDS:
        await update.message.reply_text("❌ ليس لديك صلاحية")
        return
    
    verified = db.get_verified_count()
    revenue = db.get_total_revenue()
    
    await update.message.reply_text(
        f"📊 **إحصائيات البوت**\n\n"
        f"👥 المشتركين: {verified}\n"
        f"💰 الإيرادات: ${revenue:.2f}\n",
        parse_mode='Markdown'
    )

# ===== التشغيل =====

async def main():
    """تشغيل البوت"""
    
    # عرض معلومات النظام
    logger.info(SYSTEM_INFO)
    
    # التحقق من الإعدادات
    errors = validate_config()
    if errors:
        for error in errors:
            logger.warning(error)
    
    # إنشاء Application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # إضافة handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("stats", admin_stats))
    
    # اختيار Webhook أو Polling
    if USE_WEBHOOK:
        logger.info("🚀 تشغيل البوت مع Webhook...")
        
        from webhook_server import WebhookServer
        webhook = WebhookServer(BOT_TOKEN, WEBHOOK_URL, WEBHOOK_PORT)
        await webhook.setup_webhook(application)
        await webhook.start()
        
        logger.info(f"✅ Webhook: {WEBHOOK_URL}")
    else:
        logger.info("🚀 تشغيل البوت مع Polling...")
        
        await application.initialize()
        await application.start()
        await application.updater.start_polling()
        
        logger.info("✅ Polling يعمل")
    
    # البوت يعمل الآن
    logger.info("🎉 البوت جاهز!")
    
    # انتظار إشارة التوقف
    import signal
    stop_event = asyncio.Event()
    
    def stop_handler(sig, frame):
        logger.info("⏹️ إيقاف البوت...")
        stop_event.set()
    
    signal.signal(signal.SIGINT, stop_handler)
    signal.signal(signal.SIGTERM, stop_handler)
    
    await stop_event.wait()
    
    # إيقاف
    logger.info("👋 البوت متوقف")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("👋 تم إيقاف البوت")
