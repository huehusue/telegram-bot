import os

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
ADMIN_IDS = {int(x.strip()) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip().isdigit()}
GCASH_NUMBER = os.getenv("GCASH_NUMBER", "09XXXXXXXXX")
GCASH_NAME = os.getenv("GCASH_NAME", "YOUR NAME")
DB_PATH = os.getenv("DB_PATH", "shop_bot_v4.db")
APP_NAME = os.getenv("APP_NAME", "Invite Shop")

if not BOT_TOKEN:
    raise RuntimeError("Missing BOT_TOKEN environment variable")
if not ADMIN_IDS:
    raise RuntimeError("Missing ADMIN_IDS environment variable")
