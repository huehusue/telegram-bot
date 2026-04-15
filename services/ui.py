from telegram.constants import ParseMode

async def safe_edit(context, chat_id: int, message_id: int, text: str, reply_markup=None):
    try:
        await context.bot.edit_message_text(
            chat_id=chat_id,
            message_id=message_id,
            text=text,
            reply_markup=reply_markup,
            parse_mode=ParseMode.HTML,
            disable_web_page_preview=True,
        )
    except Exception:
        pass

async def ensure_main_message(update, context, user_id: int, text: str, reply_markup):
    from services.repository import get_session
    session = get_session(user_id)
    chat_id = update.effective_chat.id
    if session and session["main_message_id"]:
        msg_id = int(session["main_message_id"])
        try:
            await context.bot.edit_message_text(
                chat_id=chat_id,
                message_id=msg_id,
                text=text,
                reply_markup=reply_markup,
                parse_mode=ParseMode.HTML,
                disable_web_page_preview=True,
            )
            return chat_id, msg_id
        except Exception:
            pass
    sent = await update.effective_chat.send_message(
        text=text,
        reply_markup=reply_markup,
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
    )
    return chat_id, sent.message_id
