@echo off
chcp 65001 >nul
color 0A
title GeneralBot Enterprise Edition

echo.
echo ╔════════════════════════════════════════════════════╗
echo ║     🤖 GeneralBot Enterprise Edition 🤖           ║
echo ╚════════════════════════════════════════════════════╝
echo.

REM التحقق من Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python غير مثبت!
    echo.
    echo 📥 حمّل Python من:
    echo https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

echo ✅ Python مثبت
echo.

REM إنشاء virtual environment إذا لم يكن موجود
if not exist "venv" (
    echo 📦 إنشاء virtual environment...
    python -m venv venv
    echo ✅ تم إنشاء venv
    echo.
)

REM تفعيل virtual environment
echo 🔄 تفعيل virtual environment...
call venv\Scripts\activate.bat

REM تثبيت/تحديث المكتبات
echo 📚 فحص المكتبات المطلوبة...
pip install --upgrade pip >nul 2>&1
pip install -r requirements.txt --quiet

if errorlevel 1 (
    echo ⚠️ بعض المكتبات لم تُثبت
    echo 🔄 محاولة التثبيت مرة أخرى...
    pip install -r requirements.txt
)

echo ✅ المكتبات جاهزة
echo.

REM التحقق من config.py
echo 🔍 فحص الإعدادات...
python -c "import config; errors = config.validate_config(); print('\n'.join(errors) if errors else '✅ الإعدادات صحيحة')"
echo.

REM عرض معلومات النظام
python -c "import config; print(config.SYSTEM_INFO)"
echo.

REM السؤال عن الوضع
echo ════════════════════════════════════════════════════
echo.
echo اختر وضع التشغيل:
echo.
echo [1] 🚀 تشغيل عادي (موصى به)
echo [2] 🔧 تشغيل مع debug
echo [3] ⚙️  ضبط الإعدادات
echo [4] 📊 عرض الإحصائيات
echo [5] ❌ خروج
echo.
set /p choice="اختر (1-5): "

if "%choice%"=="1" goto normal
if "%choice%"=="2" goto debug
if "%choice%"=="3" goto settings
if "%choice%"=="4" goto stats
if "%choice%"=="5" goto end

:normal
echo.
echo ═══════════════════════════════════════════════════
echo 🚀 تشغيل البوت...
echo ═══════════════════════════════════════════════════
echo.
python main.py
goto end

:debug
echo.
echo ═══════════════════════════════════════════════════
echo 🔧 تشغيل البوت (Debug Mode)...
echo ═══════════════════════════════════════════════════
echo.
set DEBUG=True
python main.py
goto end

:settings
echo.
echo ═══════════════════════════════════════════════════
echo ⚙️  ضبط الإعدادات
echo ═══════════════════════════════════════════════════
echo.
echo سيتم فتح config.py في المفكرة...
notepad config.py
echo.
echo ✅ تم! يمكنك الآن تشغيل البوت
pause
goto end

:stats
echo.
echo ═══════════════════════════════════════════════════
echo 📊 الإحصائيات
echo ═══════════════════════════════════════════════════
echo.
python -c "from database import Database; db = Database(); print(f'👥 المشتركين: {db.get_verified_count()}'); print(f'💰 الإيرادات: ${db.get_total_revenue():.2f}')"
echo.
pause
goto end

:end
echo.
echo ════════════════════════════════════════════════════
echo 👋 شكراً لاستخدام GeneralBot!
echo ════════════════════════════════════════════════════
echo.
pause
