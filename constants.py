PRODUCTS = {
    "CANVA_BASIC": {"code": "CANVA_BASIC", "name": "Canva Basic", "price": 1},
    "CANVA_BRANDKIT": {"code": "CANVA_BRANDKIT", "name": "Canva Brand Kit", "price": 3},
    "GPT_NOWARRANTY": {"code": "GPT_NOWARRANTY", "name": "GPT No Warranty", "price": 100},
    "GPT_WARRANTY": {"code": "GPT_WARRANTY", "name": "GPT With Warranty", "price": 130},
}
ACTIVE_ORDER_STATUSES = (
    "DRAFT",
    "WAITING_QUANTITY",
    "WAITING_CUSTOM_QUANTITY",
    "ORDER_SUMMARY",
    "WAITING_PAYMENT",
    "WAITING_PROOF",
    "PENDING_REVIEW",
    "WAITING_EMAILS_AFTER_APPROVAL",
    "PROCESSING",
    "COMPLETED",
    "WAITING_VOUCH",
)
