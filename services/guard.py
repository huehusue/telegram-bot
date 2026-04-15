import time
CLICK_LOCKS = {}
USER_COOLDOWNS = {}
LOCK_SECONDS = 0.25
COOLDOWN_SECONDS = 0.10

def lock_user_click(user_id: int) -> bool:
    now = time.monotonic()
    if now < CLICK_LOCKS.get(user_id, 0.0) or now < USER_COOLDOWNS.get(user_id, 0.0):
        return False
    CLICK_LOCKS[user_id] = now + LOCK_SECONDS
    USER_COOLDOWNS[user_id] = now + COOLDOWN_SECONDS
    return True

def release_user_click(user_id: int) -> None:
    CLICK_LOCKS.pop(user_id, None)
