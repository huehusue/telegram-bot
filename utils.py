import html
import re
from datetime import datetime, timezone

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")

def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

def peso(value) -> str:
    if value is None:
        return "₱0"
    return f"₱{int(value)}"

def esc(value) -> str:
    return html.escape("" if value is None else str(value))

def normalize_emails(raw_text: str):
    return [line.strip().lower() for line in raw_text.splitlines() if line.strip()]

def validate_email_format(email: str) -> bool:
    return EMAIL_RE.match(email) is not None
