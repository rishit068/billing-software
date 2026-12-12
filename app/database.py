import sqlite3
from contextlib import contextmanager
from datetime import datetime
from typing import Generator, Optional, List, Dict, Any
from app.config import DB_PATH, FOOTER_LINE_1, FOOTER_LINE_2, FOOTER_LINE_3

def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH), timeout=15.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

@contextmanager
def db_session() -> Generator[sqlite3.Connection, None, None]:
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def init_db():
    """Create tables if they don't exist."""
    with db_session() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price REAL NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                receipt_no TEXT UNIQUE NOT NULL,
                issued_to TEXT NOT NULL,
                invoice_date TEXT NOT NULL,
                subtotal REAL NOT NULL,
                courier_charge REAL DEFAULT 0,
                courier_collected INTEGER DEFAULT 1,
                total REAL NOT NULL,
                pdf_filename TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS invoice_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_id INTEGER NOT NULL,
                product_name TEXT NOT NULL,
                unit_price REAL NOT NULL,
                quantity INTEGER NOT NULL,
                line_total REAL NOT NULL,
                FOREIGN KEY(invoice_id) REFERENCES invoices(id) ON DELETE CASCADE
            );
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_invoices_date ON invoices(invoice_date);")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_invoices_receipt ON invoices(receipt_no);")

        # Additive migration for databases created before courier charges existed.
        columns = {row["name"] for row in conn.execute("PRAGMA table_info(invoices)")}
        if "courier_charge" not in columns:
            conn.execute("ALTER TABLE invoices ADD COLUMN courier_charge REAL DEFAULT 0")
        if "courier_collected" not in columns:
            conn.execute("ALTER TABLE invoices ADD COLUMN courier_collected INTEGER DEFAULT 1")

        # Company settings key-value store
        conn.execute("""
            CREATE TABLE IF NOT EXISTS company_settings (
                key   TEXT PRIMARY KEY,
                value TEXT NOT NULL DEFAULT ''
            );
        """)
        # Seed defaults from config.py only if rows don't exist yet
        defaults = [
            ("footer_line_1", FOOTER_LINE_1),
            ("footer_line_2", FOOTER_LINE_2),
            ("footer_line_3", FOOTER_LINE_3),
        ]
        for key, val in defaults:
            conn.execute(
                "INSERT OR IGNORE INTO company_settings (key, value) VALUES (?, ?)",
                (key, val)
            )

def get_company_settings() -> Dict[str, str]:
    """Return all company settings as a plain dict."""
    with db_session() as conn:
        rows = conn.execute("SELECT key, value FROM company_settings").fetchall()
        return {row["key"]: row["value"] for row in rows}

def save_company_settings(settings: Dict[str, str]) -> None:
    """Upsert one or more company settings keys."""
    with db_session() as conn:
        for key, value in settings.items():
            conn.execute(
                "INSERT INTO company_settings (key, value) VALUES (?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (key, value)
            )

def get_next_receipt_number(conn: Optional[sqlite3.Connection] = None) -> str:
    """Returns next strictly sequential zero-padded 5-digit receipt number starting at '00001'."""
    should_close = False
    if conn is None:
        conn = get_connection()
        should_close = True
    try:
        cursor = conn.cursor()
        # Custom receipt entries can be saved out of insertion order. Use the
        # highest all-numeric receipt instead of the newest row to avoid reusing
        # a receipt number that already exists.
        cursor.execute("""
            SELECT receipt_no
            FROM invoices
            WHERE receipt_no GLOB '[0-9]*'
              AND receipt_no NOT GLOB '*[^0-9]*'
            ORDER BY CAST(receipt_no AS INTEGER) DESC
            LIMIT 1
        """)
        row = cursor.fetchone()
        if not row or not row["receipt_no"]:
            return "00001"
        try:
            last_num = int(row["receipt_no"])
            return f"{last_num + 1:05d}"
        except ValueError:
            return "00001"
    finally:
        if should_close:
            conn.close()
