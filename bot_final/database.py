"""
نظام قاعدة البيانات الموحّد - يدعم SQLite و PostgreSQL
"""
import sqlite3
import logging
from typing import Optional, Dict, List
from datetime import datetime
import os

logger = logging.getLogger(__name__)

# استيراد config
try:
    from config import USE_POSTGRESQL, POSTGRES_HOST, POSTGRES_PORT, POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD
except:
    USE_POSTGRESQL = False

class Database:
    """نظام قاعدة بيانات موحّد"""
    
    def __init__(self, db_path="bot.db"):
        self.db_path = db_path
        self.use_postgresql = USE_POSTGRESQL
        
        if self.use_postgresql:
            try:
                import psycopg2
                from psycopg2 import pool
                self.pool = psycopg2.pool.ThreadedConnectionPool(
                    5, 20,
                    host=POSTGRES_HOST,
                    port=POSTGRES_PORT,
                    database=POSTGRES_DB,
                    user=POSTGRES_USER,
                    password=POSTGRES_PASSWORD
                )
                logger.info("✅ PostgreSQL متصل")
            except Exception as e:
                logger.warning(f"⚠️ فشل الاتصال بـ PostgreSQL: {e}")
                logger.info("🔄 التحويل لـ SQLite...")
                self.use_postgresql = False
        
        if not self.use_postgresql:
            logger.info("✅ استخدام SQLite")
        
        self.init_database()
    
    def get_connection(self):
        """الحصول على اتصال"""
        if self.use_postgresql:
            return self.pool.getconn()
        else:
            conn = sqlite3.connect(self.db_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            return conn
    
    def init_database(self):
        """إنشاء الجداول"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if self.use_postgresql:
            # PostgreSQL
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    user_id BIGINT UNIQUE NOT NULL,
                    name VARCHAR(255),
                    phone_number VARCHAR(20),
                    selected_network VARCHAR(50),
                    wallet_address TEXT,
                    txid TEXT,
                    verified BOOLEAN DEFAULT FALSE,
                    current_step VARCHAR(50) DEFAULT 'start',
                    amount_paid DECIMAL(10,2) DEFAULT 100.0,
                    payment_time TIMESTAMP,
                    subscription_end_date TIMESTAMP,
                    vip_invite_link TEXT,
                    created_at TIMESTAMP DEFAULT NOW()
                )
            """)
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_user_id ON users(user_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_verified ON users(verified)")
        else:
            # SQLite  
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER UNIQUE NOT NULL,
                    name TEXT,
                    phone_number TEXT,
                    selected_network TEXT,
                    wallet_address TEXT,
                    txid TEXT,
                    verified INTEGER DEFAULT 0,
                    current_step TEXT DEFAULT 'start',
                    amount_paid REAL DEFAULT 100.0,
                    payment_time TEXT,
                    subscription_end_date TEXT,
                    vip_invite_link TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_user_id ON users(user_id)")
        
        # جدول الشبكات
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS networks (
                network_name TEXT PRIMARY KEY,
                address TEXT NOT NULL
            )
        """)
        
        # جدول الإعدادات
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        """)
        
        # جدول المشرفين
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS admins (
                user_id {} PRIMARY KEY
            )
        """.format("BIGINT" if self.use_postgresql else "INTEGER"))
        
        conn.commit()
        if self.use_postgresql:
            self.pool.putconn(conn)
        else:
            conn.close()
        
        logger.info("✅ الجداول جاهزة")
    
    def add_user(self, user_id: int, name: str = None) -> bool:
        """إضافة مستخدم"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            if self.use_postgresql:
                cursor.execute("""
                    INSERT INTO users (user_id, name)
                    VALUES (%s, %s)
                    ON CONFLICT (user_id) DO UPDATE SET name = EXCLUDED.name
                """, (user_id, name))
            else:
                cursor.execute("""
                    INSERT OR REPLACE INTO users (user_id, name)
                    VALUES (?, ?)
                """, (user_id, name))
            
            conn.commit()
            if self.use_postgresql:
                self.pool.putconn(conn)
            else:
                conn.close()
            return True
        except Exception as e:
            logger.error(f"خطأ في add_user: {e}")
            return False
    
    def get_user(self, user_id: int) -> Optional[Dict]:
        """الحصول على مستخدم"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            param = "%s" if self.use_postgresql else "?"
            cursor.execute(f"SELECT * FROM users WHERE user_id = {param}", (user_id,))
            
            result = cursor.fetchone()
            
            if self.use_postgresql:
                self.pool.putconn(conn)
                if result:
                    columns = [desc[0] for desc in cursor.description]
                    return dict(zip(columns, result))
            else:
                conn.close()
                if result:
                    return dict(result)
            
            return None
        except Exception as e:
            logger.error(f"خطأ في get_user: {e}")
            return None
    
    def verify_user(self, user_id: int, txid: str, amount: float = 100.0):
        """تفعيل مستخدم"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            if self.use_postgresql:
                cursor.execute("""
                    UPDATE users SET
                        verified = TRUE,
                        txid = %s,
                        amount_paid = %s,
                        payment_time = NOW(),
                        subscription_end_date = NOW() + INTERVAL '30 days'
                    WHERE user_id = %s
                """, (txid, amount, user_id))
            else:
                cursor.execute("""
                    UPDATE users SET
                        verified = 1,
                        txid = ?,
                        amount_paid = ?,
                        payment_time = datetime('now'),
                        subscription_end_date = datetime('now', '+30 days')
                    WHERE user_id = ?
                """, (txid, amount, user_id))
            
            conn.commit()
            if self.use_postgresql:
                self.pool.putconn(conn)
            else:
                conn.close()
            return True
        except Exception as e:
            logger.error(f"خطأ في verify_user: {e}")
            return False
    
    def get_verified_count(self) -> int:
        """عدد المشتركين"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            if self.use_postgresql:
                cursor.execute("SELECT COUNT(*) FROM users WHERE verified = TRUE")
            else:
                cursor.execute("SELECT COUNT(*) FROM users WHERE verified = 1")
            
            count = cursor.fetchone()[0]
            
            if self.use_postgresql:
                self.pool.putconn(conn)
            else:
                conn.close()
            
            return count
        except Exception as e:
            logger.error(f"خطأ في get_verified_count: {e}")
            return 0
    
    def get_total_revenue(self) -> float:
        """إجمالي الإيرادات"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            if self.use_postgresql:
                cursor.execute("""
                    SELECT COALESCE(SUM(amount_paid), 0)
                    FROM users WHERE verified = TRUE
                """)
            else:
                cursor.execute("""
                    SELECT COALESCE(SUM(amount_paid), 0)
                    FROM users WHERE verified = 1
                """)
            
            revenue = float(cursor.fetchone()[0])
            
            if self.use_postgresql:
                self.pool.putconn(conn)
            else:
                conn.close()
            
            return revenue
        except Exception as e:
            logger.error(f"خطأ في get_total_revenue: {e}")
            return 0.0

# إنشاء instance عام
db = Database()
