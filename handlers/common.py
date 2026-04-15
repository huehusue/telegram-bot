from telegram import Update
from telegram.ext import ContextTypes
from constants import PRODUCTS
from keyboards.buyer import back_home_kb, completed_kb, order_status_kb, payment_kb, product_menu_kb, quantity_kb, summary_kb
from services.guard import lock_user_click, release_user_click
from services.render import build_home_text, build_payment_text, build_prices_text, build_quantity_text, build_status_text, build_summary_text, build_waiting_proof_text
from services.repository import clear_session, create_order, ensure_user, get_active_order_for_user, get_order, get_session, set_order_status, update_order, upsert_session
from services.ui import safe_edit

async def callback_router(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user = update.effective_user
    ensure_user(user)
    await query.answer()
    if (query.data or "").startswith("admin:"):
        return
    if not lock_user_click(user.id):
        return
    try:
        await handle_buyer_callback(update, context, query.data or "")
    finally:
        release_user_click(user.id)

async def handle_buyer_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str):
    query = update.callback_query
    user = update.effective_user
    session = get_session(user.id)
    chat_id = query.message.chat_id
    message_id = query.message.message_id

    if not session:
        upsert_session(user.id, "HOME", chat_id=chat_id, main_message_id=message_id)
        session = get_session(user.id)

    if data == "nav:home":
        clear_session(user.id)
        upsert_session(user.id, "HOME", chat_id=chat_id, main_message_id=message_id)
        await safe_edit(context, chat_id, message_id, build_home_text(), product_menu_kb())
        return

    if data == "nav:prices":
        await safe_edit(context, chat_id, message_id, build_prices_text(), back_home_kb())
        return

    if data == "nav:status":
        order = get_order(int(session["order_id"])) if session and session["order_id"] else None
        if not order:
            order = get_active_order_for_user(user.id)
        if not order:
            await safe_edit(context, chat_id, message_id, "<b>No active order found.</b>\n\nYou can create a new order below.", back_home_kb())
            return
        kb = completed_kb() if order["status"] in ("COMPLETED", "VOUCH_RECEIVED", "WAITING_VOUCH") else order_status_kb()
        await safe_edit(context, chat_id, message_id, build_status_text(order), kb)
        return

    if data.startswith("prd:"):
        product_code = data.split(":", 1)[1]
        if product_code not in PRODUCTS:
            return
        order_id = create_order(user.id)
        p = PRODUCTS[product_code]
        update_order(order_id, product_code=product_code, product_name=p["name"], unit_price_php=p["price"], buyer_main_message_id=message_id)
        set_order_status(order_id, "WAITING_QUANTITY", user.id, "buyer", f"Selected product: {p['name']}")
        upsert_session(user.id, "WAITING_QUANTITY", chat_id=chat_id, main_message_id=message_id, order_id=order_id, product_code=product_code)
        await safe_edit(context, chat_id, message_id, build_quantity_text(p["name"], p["price"]), quantity_kb())
        return

    if data.startswith("qty:"):
        if not session or not session["order_id"]:
            return
        order = get_order(int(session["order_id"]))
        choice = data.split(":", 1)[1]
        if choice == "custom":
            upsert_session(user.id, "WAITING_CUSTOM_QUANTITY", requires_text_input="quantity")
            await safe_edit(context, chat_id, message_id, "<b>🔢 Custom Quantity</b>\n\nSend the quantity as a number only.", back_home_kb())
            return
        qty = int(choice)
        total = PRODUCTS[order["product_code"]]["price"] * qty
        update_order(order["id"], quantity=qty, total_price_php=total)
        set_order_status(order["id"], "ORDER_SUMMARY", user.id, "buyer", f"Selected quantity: {qty}")
        upsert_session(user.id, "ORDER_SUMMARY", quantity=qty, requires_text_input=None)
        order = get_order(order["id"])
        await safe_edit(context, chat_id, message_id, build_summary_text(order), summary_kb())
        return

    if data == "ord:edit_qty":
        if not session or not session["product_code"]:
            return
        p = PRODUCTS[session["product_code"]]
        upsert_session(user.id, "WAITING_QUANTITY", requires_text_input=None)
        await safe_edit(context, chat_id, message_id, build_quantity_text(p["name"], p["price"]), quantity_kb())
        return

    if data == "ord:confirm":
        if not session or not session["order_id"]:
            return
        order = get_order(int(session["order_id"]))
        set_order_status(order["id"], "WAITING_PAYMENT", user.id, "buyer", "Proceeding to payment")
        upsert_session(user.id, "WAITING_PAYMENT", requires_text_input=None)
        await safe_edit(context, chat_id, message_id, build_payment_text(order), payment_kb())
        return

    if data == "pay:upload":
        if not session or not session["order_id"]:
            return
        order = get_order(int(session["order_id"]))
        set_order_status(order["id"], "WAITING_PROOF", user.id, "buyer", "Waiting for proof upload")
        upsert_session(user.id, "WAITING_PROOF", requires_text_input="proof")
        await safe_edit(context, chat_id, message_id, build_waiting_proof_text(order), back_home_kb())
        return

    if data == "ord:back_summary":
        if not session or not session["order_id"]:
            return
        order = get_order(int(session["order_id"]))
        await safe_edit(context, chat_id, message_id, build_summary_text(order), summary_kb())
        upsert_session(user.id, "ORDER_SUMMARY", requires_text_input=None)
        return

    if data == "ord:cancel":
        if session and session["order_id"]:
            order = get_order(int(session["order_id"]))
            if order and order["status"] not in ("COMPLETED", "REJECTED", "CANCELLED", "VOUCH_RECEIVED"):
                set_order_status(order["id"], "CANCELLED", user.id, "buyer", "Buyer canceled order")
        clear_session(user.id)
        upsert_session(user.id, "HOME", chat_id=chat_id, main_message_id=message_id)
        await safe_edit(context, chat_id, message_id, build_home_text(), product_menu_kb())
        return

    if data == "ord:restart":
        clear_session(user.id)
        upsert_session(user.id, "HOME", chat_id=chat_id, main_message_id=message_id)
        await safe_edit(context, chat_id, message_id, build_home_text(), product_menu_kb())
        return
