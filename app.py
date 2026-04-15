import logging
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, MessageHandler, filters
from config import BOT_TOKEN
from db import init_db
from handlers.admin import admin_callback, orders_cmd, pending_cmd
from handlers.buyer import photo_input_handler, start_cmd, text_input_handler
from handlers.common import callback_router

logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)

def main():
    init_db()
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("pending", pending_cmd))
    app.add_handler(CommandHandler("orders", orders_cmd))
    app.add_handler(CallbackQueryHandler(admin_callback, pattern=r"^admin:"))
    app.add_handler(CallbackQueryHandler(callback_router))
    app.add_handler(MessageHandler(filters.PHOTO, photo_input_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_input_handler))
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
