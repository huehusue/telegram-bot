from telegram import InlineKeyboardButton, InlineKeyboardMarkup

REJECT_REASONS = {
    "bad_proof": "Invalid or unreadable payment proof.",
    "underpaid": "Payment amount is incomplete.",
    "dup_proof": "Duplicate payment proof detected.",
    "other": "Payment proof was not approved.",
}

def admin_order_kb(order_id: int, status: str):
    rows = []
    if status == "PENDING_REVIEW":
        rows.append([InlineKeyboardButton("Approve Payment", callback_data=f"admin:approve:{order_id}"), InlineKeyboardButton("Reject Order", callback_data=f"admin:rejectmenu:{order_id}")])
    if status in ("APPROVED", "WAITING_EMAILS_AFTER_APPROVAL"):
        rows.append([InlineKeyboardButton("Waiting for Emails", callback_data=f"admin:refresh:{order_id}")])
    if status == "PROCESSING":
        rows.append([InlineKeyboardButton("Invite Successful", callback_data=f"admin:invite_success:{order_id}")])
    if status in ("COMPLETED", "WAITING_VOUCH"):
        rows.append([InlineKeyboardButton("Waiting for Vouch", callback_data=f"admin:refresh:{order_id}")])
    if not rows:
        rows = [[InlineKeyboardButton("Refresh", callback_data=f"admin:refresh:{order_id}")]]
    return InlineKeyboardMarkup(rows)

def reject_reason_kb(order_id: int):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Unreadable Proof", callback_data=f"admin:reject:{order_id}:bad_proof")],
        [InlineKeyboardButton("Underpaid", callback_data=f"admin:reject:{order_id}:underpaid")],
        [InlineKeyboardButton("Duplicate Proof", callback_data=f"admin:reject:{order_id}:dup_proof")],
        [InlineKeyboardButton("Other", callback_data=f"admin:reject:{order_id}:other")],
        [InlineKeyboardButton("Back", callback_data=f"admin:refresh:{order_id}")],
    ])
