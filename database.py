import sqlite3
import uuid
from pathlib import Path
from contextlib import closing

DB_PATH = Path(__file__).resolve().parent / "studyhub.db"


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with closing(connect()) as conn, conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                order_id TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                product_id TEXT NOT NULL,
                amount INTEGER DEFAULT 0,
                status TEXT DEFAULT 'pending',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)


def save_user(user_id, username, first_name):
    with closing(connect()) as conn, conn:
        conn.execute("""
            INSERT INTO users (user_id, username, first_name)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                username = excluded.username,
                first_name = excluded.first_name
        """, (user_id, username, first_name))


def create_order(user_id, product_id):
    order_id = "SH-" + uuid.uuid4().hex.upper()

    with closing(connect()) as conn, conn:
        conn.execute("""
            INSERT INTO orders
            (order_id, user_id, product_id, amount, status)
            VALUES (?, ?, ?, 0, 'pending')
        """, (order_id, user_id, product_id))

    return order_id


def update_order(order_id, status):
    with closing(connect()) as conn, conn:
        conn.execute("""
            UPDATE orders
            SET status = ?
            WHERE order_id = ?
        """, (status, order_id))


def get_orders(user_id):
    with closing(connect()) as conn:
        return conn.execute("""
            SELECT order_id, product_id, amount,
                   status, created_at
            FROM orders
            WHERE user_id = ?
            ORDER BY created_at DESC
        """, (user_id,)).fetchall()


def get_stats():
    with closing(connect()) as conn:
        users = conn.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]

        orders = conn.execute(
            "SELECT COUNT(*) FROM orders"
        ).fetchone()[0]

        delivered = conn.execute("""
            SELECT COUNT(*) FROM orders
            WHERE status = 'delivered'
        """).fetchone()[0]

    return users, orders, delivered


if __name__ == "__main__":
    init_db()
    print("StudyHub database initialized successfully.")