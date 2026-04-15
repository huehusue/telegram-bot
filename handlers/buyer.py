from telegram import Update
from telegram.ext import ContextTypes
from keyboards.buyer import order_status_kb, vouch_done_kb
from services.notifications import notify_admins, notify_admins_vouch_photo, notify_admins_vouch_text
from services.render import (
    build_home_text,
    build_pending_text,
    build_processing_text,
    build_vouch_received_text,
)
from services.repository import (
    add_risk_flag,
    duplicate_proof_exists,
    ensure_user,
    get_order,
    get_session,
    increment_vouch_count,
    replace_order_emails,
    save_vouch,
    set_order_status,
    update_order,
    upsert_session,
)
from services.ui import ensure_main_message, safe_edit
from services.validation import validate_emails
from utils import normalize_emails

async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    ensure_user(user)
    chat_id, msg_id = await ensure_main_message(
        update,
        context,
        user.id,
        build_home_text(),
        __import__("keyboards.buyer", fromlist=["product_menu_kb"]).product_menu_kb(),
    )
    upsert_session(user.id, "HOME", chat_id=chat_id, main_message_id=msg_id)

async def text_input_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    ensure_user(user)
    session = get_session(user.id)
    if not session:
        return
    text = (update.message.text or "").strip()
    if not text:
        return

    if session["requires_text_input"] == "quantity":
        if not text.isdigit() or int(text) <= 0 or int(text) > 100:
            await update.message.reply_text("Please send a valid quantity between 1 and 100.")
            return
        order = get_order(int(session["order_id"]))
        qty = int(text)
        total = __import__("constants", fromlist=["PRODUCTS"]).PRODUCTS[order["product_code"]]["price"] * qty
        update_order(order["id"], quantity=qty, total_price_php=total)
        set_order_status(order["id"], "ORDER_SUMMARY", user.id, "buyer", f"Entered custom quantity: {qty}")
        upsert_session(user.id, "ORDER_SUMMARY", quantity=qty, requires_text_input=None)
        order = get_order(order["id"])
        await safe_edit(
            context,
            int(session["chat_id"]),
            int(session["main_message_id"]),
            __import__("services.render", fromlist=["build_summary_text"]).build_summary_text(order),
            __import__("keyboards.buyer", fromlist=["summary_kb"]).summary_kb(),
        )
        return

    if session["requires_text_input"] == "emails_after_approval":
        order = get_order(int(session["order_id"]))
        emails = normalize_emails(text)
        ok, reason = validate_emails(emails, int(order["quantity"]))
        if not ok:
            await update.message.reply_text(reason)
            return
        replace_order_emails(order["id"], emails)
        set_order_status(order["id"], "PROCESSING", user.id, "buyer", "Buyer submitted emails after approval")
        upsert_session(user.id, "PROCESSING", requires_text_input=None)
        order = get_order(order["id"])
        await safe_edit(context, int(session["chat_id"]), int(session["main_message_id"]), build_processing_text(order), order_status_kb())
        await context.bot.send_message(
            chat_id=user.id,
            text=(
                f"<b>Emails Received</b>\n\n"
                f"<b>Order ID:</b> {order['order_code']}\n"
                f"We received your email list. Your order is now being processed."
            ),
            parse_mode="HTML",
        )
        await notify_admins(context, order["id"])
        return

    if session["requires_text_input"] == "vouch_text":
        order = get_order(int(session["order_id"]))
        save_vouch(order["id"], user.id, "text", message_text=text)
        set_order_status(order["id"], "VOUCH_RECEIVED", user.id, "buyer", "Buyer sent text vouch")
        increment_vouch_count(user.id)
        upsert_session(user.id, "VOUCH_RECEIVED", requires_text_input=None)
        await notify_admins_vouch_text(context, order["id"], text)
        await safe_edit(context, int(session["chat_id"]), int(session["main_message_id"]), build_vouch_received_text(order), vouch_done_kb())
        await context.bot.send_message(chat_id=user.id, text=build_vouch_received_text(order), parse_mode="HTML")

async def photo_input_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    ensure_user(user)
    session = get_session(user.id)
    if not session or not update.message.photo:
        return
    order = get_order(int(session["order_id"])) if session["order_id"] else None
    photo = update.message.photo[-1]

    if session["requires_text_input"] == "proof":
        if duplicate_proof_exists(photo.file_unique_id, order["id"]):
            add_risk_flag(order["id"], "DUPLICATE_PROOF")
        update_order(order["id"], proof_file_unique_id=photo.file_unique_id, proof_file_id=photo.file_id)
        set_order_status(order["id"], "PENDING_REVIEW", user.id, "buyer", "Buyer uploaded payment proof")
        upsert_session(user.id, "PENDING_REVIEW", requires_text_input=None)
        order = get_order(order["id"])
        await safe_edit(context, int(session["chat_id"]), int(session["main_message_id"]), build_pending_text(order), order_status_kb())
        await context.bot.send_message(
            chat_id=user.id,
            text=(
                f"<b>Payment Proof Received</b>\n\n"
                f"<b>Order ID:</b> {order['order_code']}\n"
                "Your screenshot has been submitted for review."
            ),
            parse_mode="HTML",
        )
        await notify_admins(context, order["id"])
        return

    if session["requires_text_input"] == "vouch_text":
        save_vouch(order["id"], user.id, "photo", telegram_file_id=photo.file_id, telegram_file_unique_id=photo.file_unique_id)
        set_order_status(order["id"], "VOUCH_RECEIVED", user.id, "buyer", "Buyer sent photo vouch")
        increment_vouch_count(user.id)
        upsert_session(user.id, "VOUCH_RECEIVED", requires_text_input=None)
        await notify_admins_vouch_photo(context, order["id"], photo.file_id)
        await safe_edit(context, int(session["chat_id"]), int(session["main_message_id"]), build_vouch_received_text(order), vouch_done_kb())
        await context.bot.send_message(chat_id=user.id, text=build_vouch_received_text(order), parse_mode="HTML")
