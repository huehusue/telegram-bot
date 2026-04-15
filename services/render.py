from config import GCASH_NAME, GCASH_NUMBER, APP_NAME
from utils import esc, peso

def build_home_text():
    return (
        f"<b>{esc(APP_NAME)}</b>\n\n"
        "Choose a product below to begin your order.\n\n"
        "<b>Available Products</b>\n"
        "• Canva Basic — ₱1\n"
        "• Canva Brand Kit — ₱3\n"
        "• GPT No Warranty — ₱100\n"
        "• GPT With Warranty — ₱130\n\n"
        "<b>Important</b>\n"
        "• Payment is required before email submission\n"
        "• Upload payment screenshot only\n"
        "• Orders are reviewed manually by admin"
    )

def build_prices_text():
    return (
        "<b>Price List</b>\n\n"
        "• Canva Basic — ₱1\n"
        "• Canva Brand Kit — ₱3\n"
        "• GPT No Warranty — ₱100\n"
        "• GPT With Warranty — ₱130\n\n"
        "<b>Order Flow</b>\n"
        "1. Choose product\n"
        "2. Choose quantity\n"
        "3. Complete payment\n"
        "4. Upload payment screenshot\n"
        "5. Wait for approval\n"
        "6. Submit emails after approval\n"
        "7. Send vouch after successful completion"
    )

def build_quantity_text(product_name: str, price: int):
    return (
        "<b>Create Order</b>\n"
        "<i>Step 1 of 5</i>\n\n"
        f"<b>Product:</b> {esc(product_name)}\n"
        f"<b>Price per slot:</b> {peso(price)}\n\n"
        "Select the quantity for this order."
    )

def build_summary_text(order):
    return (
        "<b>Review Order</b>\n"
        "<i>Step 2 of 5</i>\n\n"
        f"<b>Order ID:</b> {esc(order['order_code'])}\n"
        f"<b>Product:</b> {esc(order['product_name'])}\n"
        f"<b>Quantity:</b> {order['quantity']}\n"
        f"<b>Total:</b> {peso(order['total_price_php'])}\n\n"
        "Confirm the details below and proceed to payment."
    )

def build_payment_text(order):
    return (
        "<b>Payment</b>\n"
        "<i>Step 3 of 5</i>\n\n"
        f"<b>Order ID:</b> {esc(order['order_code'])}\n"
        f"<b>Total Amount:</b> {peso(order['total_price_php'])}\n\n"
        f"<b>GCash Number:</b> {esc(GCASH_NUMBER)}\n"
        f"<b>GCash Name:</b> {esc(GCASH_NAME)}\n\n"
        "After payment, upload your screenshot only."
    )

def build_waiting_proof_text(order):
    return (
        "<b>Upload Payment Proof</b>\n"
        "<i>Step 4 of 5</i>\n\n"
        f"<b>Order ID:</b> {esc(order['order_code'])}\n"
        "Please send your payment screenshot now."
    )

def build_pending_text(order):
    risk_note = "\n\n<i>This order is under additional review.</i>" if (order["risk_flags"] or "") else ""
    return (
        "<b>Order Submitted</b>\n\n"
        f"<b>Order ID:</b> {esc(order['order_code'])}\n"
        "<b>Status:</b> Pending Review\n\n"
        "Your payment proof has been received. Please wait for admin approval."
        f"{risk_note}"
    )

def build_approved_waiting_emails_text(order):
    return (
        "<b>Payment Approved</b>\n"
        "<i>Step 5 of 5</i>\n\n"
        f"<b>Order ID:</b> {esc(order['order_code'])}\n"
        f"<b>Quantity:</b> {order['quantity']}\n\n"
        f"Please send <b>{order['quantity']}</b> email(s), one per line.\n"
        "Use existing and accessible email only."
    )

def build_processing_text(order):
    return (
        "<b>Processing</b>\n\n"
        f"<b>Order ID:</b> {esc(order['order_code'])}\n"
        "Your invite is now being processed."
    )

def build_completed_text(order):
    return (
        "<b>Invite Successful</b>\n\n"
        f"<b>Order ID:</b> {esc(order['order_code'])}\n"
        "The invite has been sent to your submitted email(s).\n"
        "Please check your inbox and spam folder."
    )

def build_vouch_request_text(order):
    return (
        "<b>Vouch Request</b>\n\n"
        f"<b>Order ID:</b> {esc(order['order_code'])}\n"
        "If everything is okay, please send your vouch now.\n\n"
        "Accepted formats:\n"
        "• text\n"
        "• screenshot\n"
        "• photo"
    )

def build_vouch_received_text(order):
    return (
        "<b>Vouch Received</b>\n\n"
        f"<b>Order ID:</b> {esc(order['order_code'])}\n"
        "Thank you for your feedback."
    )

def build_status_text(order):
    return (
        "<b>Order Status</b>\n\n"
        f"<b>Order ID:</b> {esc(order['order_code'])}\n"
        f"<b>Product:</b> {esc(order['product_name'] or '-')}\n"
        f"<b>Quantity:</b> {order['quantity'] or '-'}\n"
        f"<b>Total:</b> {peso(order['total_price_php'])}\n"
        f"<b>Status:</b> {esc(order['status'])}\n"
    )

def build_rejected_text(order):
    return (
        "<b>Order Rejected</b>\n\n"
        f"<b>Order ID:</b> {esc(order['order_code'])}\n"
        f"<b>Reason:</b> {esc(order['reject_reason'] or 'No reason provided.')}\n\n"
        "Please start a new order and submit a valid payment proof."
    )

def build_admin_text(order, buyer, emails):
    username = f"@{buyer['telegram_username']}" if buyer and buyer["telegram_username"] else "(no username)"
    email_lines = "\n".join([f"{i+1}. {esc(email)}" for i, email in enumerate(emails)]) or "-"
    return (
        "<b>Order Review</b>\n\n"
        f"<b>Order ID:</b> {esc(order['order_code'])}\n"
        f"<b>Buyer:</b> {esc(username)}\n"
        f"<b>Telegram ID:</b> {order['buyer_telegram_id']}\n\n"
        f"<b>Product:</b> {esc(order['product_name'] or '-')}\n"
        f"<b>Quantity:</b> {order['quantity'] or '-'}\n"
        f"<b>Total:</b> {peso(order['total_price_php'])}\n"
        f"<b>Status:</b> {esc(order['status'])}\n"
        f"<b>Risk Flags:</b> {esc(order['risk_flags'] or '-')}\n\n"
        f"<b>Emails</b>\n{email_lines}"
    )

def build_admin_vouch_text(order, buyer, vouch_type, message_text=None):
    username = f"@{buyer['telegram_username']}" if buyer and buyer["telegram_username"] else "(no username)"
    base = (
        "<b>New Vouch Received</b>\n\n"
        f"<b>Order ID:</b> {esc(order['order_code'])}\n"
        f"<b>Buyer:</b> {esc(username)}\n"
        f"<b>Type:</b> {esc(vouch_type)}\n"
    )
    if message_text:
        base += f"\n<b>Message</b>\n{esc(message_text)}"
    return base
