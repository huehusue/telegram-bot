from config import ADMIN_IDS
from keyboards.admin import admin_order_kb
from services.render import build_admin_text, build_admin_vouch_text
from services.repository import get_order, get_order_emails, get_user, get_session
from services.ui import safe_edit

async def notify_admins(context, order_id: int):
    order = get_order(order_id)
    if not order:
        return
    buyer = get_user(int(order["buyer_telegram_id"]))
    emails = get_order_emails(order_id)
    text = build_admin_text(order, buyer, emails)
    kb = admin_order_kb(order_id, order["status"])
    for admin_id in ADMIN_IDS:
        if order["proof_file_id"]:
            try:
                await context.bot.send_photo(chat_id=admin_id, photo=order["proof_file_id"], caption=text, parse_mode="HTML", reply_markup=kb)
                continue
            except Exception:
                pass
        await context.bot.send_message(chat_id=admin_id, text=text, parse_mode="HTML", reply_markup=kb, disable_web_page_preview=True)

async def notify_admins_vouch_text(context, order_id: int, message_text: str):
    order = get_order(order_id)
    buyer = get_user(int(order["buyer_telegram_id"]))
    text = build_admin_vouch_text(order, buyer, "text", message_text)
    for admin_id in ADMIN_IDS:
        await context.bot.send_message(chat_id=admin_id, text=text, parse_mode="HTML", disable_web_page_preview=True)

async def notify_admins_vouch_photo(context, order_id: int, file_id: str, caption_text: str = None):
    order = get_order(order_id)
    buyer = get_user(int(order["buyer_telegram_id"]))
    text = build_admin_vouch_text(order, buyer, "photo", caption_text)
    for admin_id in ADMIN_IDS:
        await context.bot.send_photo(chat_id=admin_id, photo=file_id, caption=text, parse_mode="HTML")

async def push_buyer_status_card(context, buyer_id: int, text: str, kb=None):
    session = get_session(buyer_id)
    if session and session["chat_id"] and session["main_message_id"]:
        await safe_edit(context, int(session["chat_id"]), int(session["main_message_id"]), text, kb)
    else:
        await context.bot.send_message(chat_id=buyer_id, text=text, parse_mode="HTML", reply_markup=kb)
