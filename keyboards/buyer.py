from telegram import InlineKeyboardButton, InlineKeyboardMarkup

def product_menu_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Canva Basic — ₱1", callback_data="prd:CANVA_BASIC")],
        [InlineKeyboardButton("Canva Brand Kit — ₱3", callback_data="prd:CANVA_BRANDKIT")],
        [InlineKeyboardButton("GPT No Warranty — ₱100", callback_data="prd:GPT_NOWARRANTY")],
        [InlineKeyboardButton("GPT With Warranty — ₱130", callback_data="prd:GPT_WARRANTY")],
        [InlineKeyboardButton("Price List", callback_data="nav:prices"), InlineKeyboardButton("My Order", callback_data="nav:status")],
    ])

def quantity_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("1", callback_data="qty:1"), InlineKeyboardButton("2", callback_data="qty:2"), InlineKeyboardButton("3", callback_data="qty:3")],
        [InlineKeyboardButton("5", callback_data="qty:5"), InlineKeyboardButton("Custom", callback_data="qty:custom")],
        [InlineKeyboardButton("Back", callback_data="nav:home")],
    ])

def summary_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Proceed to Payment", callback_data="ord:confirm")],
        [InlineKeyboardButton("Change Quantity", callback_data="ord:edit_qty")],
        [InlineKeyboardButton("Cancel Order", callback_data="ord:cancel")],
    ])

def payment_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Upload Proof", callback_data="pay:upload")],
        [InlineKeyboardButton("Back", callback_data="ord:back_summary"), InlineKeyboardButton("Cancel", callback_data="ord:cancel")],
    ])

def back_home_kb():
    return InlineKeyboardMarkup([[InlineKeyboardButton("Back", callback_data="nav:home")]])

def rejected_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Start New Order", callback_data="ord:restart")],
        [InlineKeyboardButton("View Prices", callback_data="nav:prices")],
    ])

def completed_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Start New Order", callback_data="ord:restart")],
        [InlineKeyboardButton("My Order", callback_data="nav:status")],
    ])

def order_status_kb():
    return InlineKeyboardMarkup([[InlineKeyboardButton("Back", callback_data="nav:home")]])

def vouch_done_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Start New Order", callback_data="ord:restart")],
        [InlineKeyboardButton("My Order", callback_data="nav:status")],
    ])
