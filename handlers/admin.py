from telegram import Update
from telegram.ext import ContextTypes
from config import ADMIN_IDS
from keyboards.admin import admin_order_kb, reject_reason_kb, REJECT_REASONS
from keyboards.buyer import completed_kb, rejected_kb
from services.notifications import push_buyer_status_card
from services.render import (
    build_admin_text,
    build_approved_waiting_emails_text,
    build_completed_text,
    build_rejected_text,
    build_vouch_request_text,
)
from services.repository import (
    clear_session,
    get_order,
    get_order_emails,
    get_user,
    increment_completed_count,
    increment_rejected_count,
    mark_order_emails_invited,
    set_order_status,
    update_order,
    upsert_session,
)

def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS

async def admin_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = update.effective_user.id
    if not is_admin(user_id):
        await query.answer()
        return
    await query.answer()
    data = query.data or ""
    parts = data.split(":")
    if len(parts) < 3:
        return
    action = parts[1]
    order_id = int(parts[2])
    order = get_order(order_id)
    if not order:
        return

    if action == "rejectmenu":
        if query.message.photo:
            await query.edit_message_caption(caption="Choose a reject reason:", reply_markup=reject_reason_kb(order_id))
        else:
            await query.edit_message_text(text="Choose a reject reason:", reply_markup=reject_reason_kb(order_id))
        return

    if action == "approve" and order["status"] == "PENDING_REVIEW":
        set_order_status(order_id, "APPROVED", user_id, "admin", "Payment approved")
        set_order_status(order_id, "WAITING_EMAILS_AFTER_APPROVAL", user_id, "admin", "Waiting for buyer emails")
        order = get_order(order_id)
        upsert_session(
            int(order["buyer_telegram_id"]),
            state="WAITING_EMAILS_AFTER_APPROVAL",
            order_id=order_id,
            requires_text_input="emails_after_approval",
        )
        # update main card
        await push_buyer_status_card(
            context,
            int(order["buyer_telegram_id"]),
            build_approved_waiting_emails_text(order),
            None,
        )
        # send separate attention message so buyer notices
        await context.bot.send_message(
            chat_id=int(order["buyer_telegram_id"]),
            text=(
                f"<b>Payment Approved</b>\n\n"
                f"<b>Order ID:</b> {order['order_code']}\n"
                f"Please send {order['quantity']} email(s) now, one per line."
            ),
            parse_mode="HTML",
        )

    elif action == "invite_success" and order["status"] == "PROCESSING":
        mark_order_emails_invited(order_id)
        set_order_status(order_id, "COMPLETED", user_id, "admin", "Invite marked successful")
        set_order_status(order_id, "WAITING_VOUCH", user_id, "admin", "Waiting for buyer vouch")
        increment_completed_count(int(order["buyer_telegram_id"]))
        order = get_order(order_id)
        upsert_session(
            int(order["buyer_telegram_id"]),
            state="WAITING_VOUCH",
            order_id=order_id,
            requires_text_input="vouch_text",
        )
        # update main card
        await push_buyer_status_card(
            context,
            int(order["buyer_telegram_id"]),
            build_completed_text(order),
            completed_kb(),
        )
        # send separate success + vouch messages so buyer notices
        await context.bot.send_message(
            chat_id=int(order["buyer_telegram_id"]),
            text=build_completed_text(order),
            parse_mode="HTML",
        )
        await context.bot.send_message(
            chat_id=int(order["buyer_telegram_id"]),
            text=build_vouch_request_text(order),
            parse_mode="HTML",
        )

    elif action == "reject":
        reason_key = parts[3] if len(parts) > 3 else "bad_proof"
        reason = REJECT_REASONS.get(reason_key, "Payment proof was not approved.")
        update_order(order_id, reject_reason=reason)
        set_order_status(order_id, "REJECTED", user_id, "admin", reason)
        increment_rejected_count(int(order["buyer_telegram_id"]))
        order = get_order(order_id)
        clear_session(int(order["buyer_telegram_id"]))
        await push_buyer_status_card(
            context,
            int(order["buyer_telegram_id"]),
            build_rejected_text(order),
            rejected_kb(),
        )
        await context.bot.send_message(
            chat_id=int(order["buyer_telegram_id"]),
            text=build_rejected_text(order),
            parse_mode="HTML",
            reply_markup=rejected_kb(),
        )

    order = get_order(order_id)
    buyer = get_user(int(order["buyer_telegram_id"]))
    emails = get_order_emails(order_id)
    text = build_admin_text(order, buyer, emails)
    kb = admin_order_kb(order_id, order["status"])
    try:
        if query.message.photo:
            await query.edit_message_caption(caption=text, parse_mode="HTML", reply_markup=kb)
        else:
            await query.edit_message_text(text=text, parse_mode="HTML", reply_markup=kb)
    except Exception:
        pass

async def pending_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    from services.repository import list_orders_by_status
    rows = list_orders_by_status("PENDING_REVIEW", 20)
    if not rows:
        await update.message.reply_text("No pending review orders.")
        return
    await update.message.reply_text("\n".join(["Pending review orders:"] + [f"- {row['order_code']} | {row['product_name'] or '-'} | {row['status']}" for row in rows]))

async def orders_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    from services.repository import list_recent_orders
    rows = list_recent_orders(20)
    if not rows:
        await update.message.reply_text("No orders yet.")
        return
    await update.message.reply_text("\n".join(["Recent orders:"] + [f"- {row['order_code']} | {row['product_name'] or '-'} | {row['status']}" for row in rows]))
