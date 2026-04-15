import sqlite3
import threading
from contextlib import closing
from config import DB_PATH

DB_WRITE_LOCK = threading.RLock()

def connect():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=30, isolation_level=None)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with closing(connect()) as conn:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        conn.execute("PRAGMA busy_timeout=30000;")
        conn.executescript(
            '''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_user_id INTEGER UNIQUE NOT NULL,
                telegram_username TEXT,
                first_name TEXT,
                last_name TEXT,
                role TEXT NOT NULL DEFAULT 'buyer',
                total_rejected_orders INTEGER NOT NULL DEFAULT 0,
                total_completed_orders INTEGER NOT NULL DEFAULT 0,
                total_vouches INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_code TEXT UNIQUE NOT NULL,
                buyer_telegram_id INTEGER NOT NULL,
                product_code TEXT,
                product_name TEXT,
                quantity INTEGER,
                unit_price_php REAL,
                total_price_php REAL,
                status TEXT NOT NULL,
                reject_reason TEXT,
                proof_file_unique_id TEXT,
                proof_file_id TEXT,
                risk_flags TEXT,
                buyer_main_message_id INTEGER,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                approved_at TEXT,
                processing_started_at TEXT,
                completed_at TEXT,
                vouch_received_at TEXT
            );

            CREATE TABLE IF NOT EXISTS order_emails (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                email_index INTEGER NOT NULL,
                email TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'SUBMITTED',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                UNIQUE(order_id, email),
                UNIQUE(order_id, email_index)
            );

            CREATE TABLE IF NOT EXISTS sessions (
                buyer_telegram_id INTEGER PRIMARY KEY,
                state TEXT NOT NULL,
                order_id INTEGER,
                chat_id INTEGER,
                main_message_id INTEGER,
                product_code TEXT,
                quantity INTEGER,
                requires_text_input TEXT,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS status_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                old_status TEXT,
                new_status TEXT NOT NULL,
                actor_telegram_id INTEGER,
                actor_role TEXT NOT NULL,
                notes TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS vouches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                buyer_telegram_id INTEGER NOT NULL,
                vouch_type TEXT NOT NULL,
                message_text TEXT,
                telegram_file_id TEXT,
                telegram_file_unique_id TEXT,
                created_at TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_orders_buyer_status ON orders (buyer_telegram_id, status);
            CREATE INDEX IF NOT EXISTS idx_orders_status ON orders (status);
            CREATE INDEX IF NOT EXISTS idx_order_emails_order ON order_emails (order_id);
            CREATE INDEX IF NOT EXISTS idx_vouches_order ON vouches (order_id);
            '''
        )
