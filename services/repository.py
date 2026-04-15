from contextlib import closing
from typing import List
from db import connect, DB_WRITE_LOCK
from utils import now_iso
from constants import ACTIVE_ORDER_STATUSES
from config import ADMIN_IDS

def ensure_user(tg_user):
    with DB_WRITE_LOCK, closing(connect()) as conn:
        row = conn.execute("SELECT id FROM users WHERE telegram_user_id=?", (tg_user.id,)).fetchone()
        if row:
            conn.execute(
                'UPDATE users SET telegram_username=?, first_name=?, last_name=?, updated_at=? WHERE telegram_user_id=?',
                (tg_user.username, tg_user.first_name, tg_user.last_name, now_iso(), tg_user.id),
            )
        else:
            role = "admin" if tg_user.id in ADMIN_IDS else "buyer"
            conn.execute(
                'INSERT INTO users (telegram_user_id, telegram_username, first_name, last_name, role, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)',
                (tg_user.id, tg_user.username, tg_user.first_name, tg_user.last_name, role, now_iso(), now_iso()),
            )

def get_user(user_id: int):
    with closing(connect()) as conn:
        return conn.execute("SELECT * FROM users WHERE telegram_user_id=?", (user_id,)).fetchone()

def get_session(user_id: int):
    with closing(connect()) as conn:
        return conn.execute("SELECT * FROM sessions WHERE buyer_telegram_id=?", (user_id,)).fetchone()

def upsert_session(user_id: int, state: str, chat_id=None, main_message_id=None, order_id=None, product_code=None, quantity=None, requires_text_input=None):
    existing = get_session(user_id)
    with DB_WRITE_LOCK, closing(connect()) as conn:
        if existing:
            conn.execute(
                'UPDATE sessions SET state=?, order_id=COALESCE(?, order_id), chat_id=COALESCE(?, chat_id), main_message_id=COALESCE(?, main_message_id), product_code=COALESCE(?, product_code), quantity=COALESCE(?, quantity), requires_text_input=?, updated_at=? WHERE buyer_telegram_id=?',
                (state, order_id, chat_id, main_message_id, product_code, quantity, requires_text_input, now_iso(), user_id),
            )
        else:
            conn.execute(
                'INSERT INTO sessions (buyer_telegram_id, state, order_id, chat_id, main_message_id, product_code, quantity, requires_text_input, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
                (user_id, state, order_id, chat_id, main_message_id, product_code, quantity, requires_text_input, now_iso()),
            )

def clear_session(user_id: int):
    with DB_WRITE_LOCK, closing(connect()) as conn:
        conn.execute("DELETE FROM sessions WHERE buyer_telegram_id=?", (user_id,))

def generate_order_code(order_id: int) -> str:
    from datetime import datetime
    return f"ORD-{datetime.now().strftime('%Y%m%d')}-{order_id:04d}"

def get_active_order_for_user(user_id: int):
    qmarks = ",".join(["?"] * len(ACTIVE_ORDER_STATUSES))
    with closing(connect()) as conn:
        return conn.execute(
            f"SELECT * FROM orders WHERE buyer_telegram_id=? AND status IN ({qmarks}) ORDER BY id DESC LIMIT 1",
            (user_id, *ACTIVE_ORDER_STATUSES),
        ).fetchone()

def create_order(user_id: int) -> int:
    active = get_active_order_for_user(user_id)
    if active:
        return int(active["id"])
    with DB_WRITE_LOCK, closing(connect()) as conn:
        cur = conn.execute(
            'INSERT INTO orders (order_code, buyer_telegram_id, status, risk_flags, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)',
            ("TEMP", user_id, "DRAFT", "", now_iso(), now_iso()),
        )
        order_id = int(cur.lastrowid)
        conn.execute("UPDATE orders SET order_code=?, updated_at=? WHERE id=?", (generate_order_code(order_id), now_iso(), order_id))
        conn.execute(
            'INSERT INTO status_logs (order_id, old_status, new_status, actor_telegram_id, actor_role, notes, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)',
            (order_id, None, "DRAFT", user_id, "buyer", "Order created", now_iso()),
        )
        return order_id

def get_order(order_id: int):
    with closing(connect()) as conn:
        return conn.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()

def update_order(order_id: int, **kwargs):
    if not kwargs:
        return
    cols = list(kwargs.keys())
    sets = ", ".join(f"{c}=?" for c in cols)
    vals = [kwargs[c] for c in cols] + [now_iso(), order_id]
    with DB_WRITE_LOCK, closing(connect()) as conn:
        conn.execute(f"UPDATE orders SET {sets}, updated_at=? WHERE id=?", vals)

def set_order_status(order_id: int, new_status: str, actor_id, actor_role: str, notes=None):
    order = get_order(order_id)
    if not order:
        return
    payload = {"status": new_status}
    if new_status == "APPROVED":
        payload["approved_at"] = now_iso()
    elif new_status == "PROCESSING":
        payload["processing_started_at"] = now_iso()
    elif new_status == "COMPLETED":
        payload["completed_at"] = now_iso()
    elif new_status == "VOUCH_RECEIVED":
        payload["vouch_received_at"] = now_iso()
    with DB_WRITE_LOCK, closing(connect()) as conn:
        cols = list(payload.keys())
        sets = ", ".join(f"{c}=?" for c in cols)
        vals = [payload[c] for c in cols] + [now_iso(), order_id]
        conn.execute(f"UPDATE orders SET {sets}, updated_at=? WHERE id=?", vals)
        conn.execute(
            'INSERT INTO status_logs (order_id, old_status, new_status, actor_telegram_id, actor_role, notes, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)',
            (order_id, order["status"], new_status, actor_id, actor_role, notes, now_iso()),
        )

def replace_order_emails(order_id: int, emails: List[str]):
    with DB_WRITE_LOCK, closing(connect()) as conn:
        conn.execute("DELETE FROM order_emails WHERE order_id=?", (order_id,))
        for idx, email in enumerate(emails, start=1):
            conn.execute(
                'INSERT INTO order_emails (order_id, email_index, email, status, created_at, updated_at) VALUES (?, ?, ?, "SUBMITTED", ?, ?)',
                (order_id, idx, email, now_iso(), now_iso()),
            )

def get_order_emails(order_id: int) -> List[str]:
    with closing(connect()) as conn:
        rows = conn.execute("SELECT email FROM order_emails WHERE order_id=? ORDER BY email_index ASC", (order_id,)).fetchall()
        return [r["email"] for r in rows]

def mark_order_emails_invited(order_id: int):
    with DB_WRITE_LOCK, closing(connect()) as conn:
        conn.execute("UPDATE order_emails SET status='INVITED', updated_at=? WHERE order_id=?", (now_iso(), order_id))

def duplicate_proof_exists(file_unique_id: str, current_order_id: int) -> bool:
    with closing(connect()) as conn:
        row = conn.execute('SELECT id FROM orders WHERE proof_file_unique_id=? AND id != ? AND proof_file_unique_id IS NOT NULL LIMIT 1', (file_unique_id, current_order_id)).fetchone()
        return row is not None

def add_risk_flag(order_id: int, flag: str):
    order = get_order(order_id)
    if not order:
        return
    current = (order["risk_flags"] or "").strip()
    items = [x for x in current.split("|") if x]
    if flag not in items:
        items.append(flag)
    update_order(order_id, risk_flags="|".join(items))

def increment_rejected_count(user_id: int):
    with DB_WRITE_LOCK, closing(connect()) as conn:
        conn.execute("UPDATE users SET total_rejected_orders=total_rejected_orders+1, updated_at=? WHERE telegram_user_id=?", (now_iso(), user_id))

def increment_completed_count(user_id: int):
    with DB_WRITE_LOCK, closing(connect()) as conn:
        conn.execute("UPDATE users SET total_completed_orders=total_completed_orders+1, updated_at=? WHERE telegram_user_id=?", (now_iso(), user_id))

def increment_vouch_count(user_id: int):
    with DB_WRITE_LOCK, closing(connect()) as conn:
        conn.execute("UPDATE users SET total_vouches=total_vouches+1, updated_at=? WHERE telegram_user_id=?", (now_iso(), user_id))

def save_vouch(order_id: int, buyer_id: int, vouch_type: str, message_text=None, telegram_file_id=None, telegram_file_unique_id=None):
    with DB_WRITE_LOCK, closing(connect()) as conn:
        conn.execute(
            'INSERT INTO vouches (order_id, buyer_telegram_id, vouch_type, message_text, telegram_file_id, telegram_file_unique_id, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)',
            (order_id, buyer_id, vouch_type, message_text, telegram_file_id, telegram_file_unique_id, now_iso()),
        )

def list_orders_by_status(status: str, limit: int = 20):
    with closing(connect()) as conn:
        return conn.execute("SELECT * FROM orders WHERE status=? ORDER BY id DESC LIMIT ?", (status, limit)).fetchall()

def list_recent_orders(limit: int = 20):
    with closing(connect()) as conn:
        return conn.execute("SELECT * FROM orders ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
