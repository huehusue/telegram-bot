from utils import validate_email_format

def validate_emails(emails, expected_count: int):
    if len(emails) != expected_count:
        return False, f"Expected {expected_count} email(s), but received {len(emails)}."
    if len(set(emails)) != len(emails):
        return False, "Duplicate emails are not allowed in the same order."
    for email in emails:
        if not validate_email_format(email):
            return False, f"Invalid email format: {email}"
    return True, "OK"
