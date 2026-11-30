import re

def validate_password(password):
    errors = []

    if len(password) < 8:
        errors.append("Password must be at least 8 characters long")

    if not re.search(r"[A-Z]", password):
        errors.append("Password must contain at least one upp case letter")

    if not re.search(r"[a-z]", password):
        errors.append("Password must contain at least one lower case letter")

    if not re.search(r"[!@#$%^&*()_+\-=\[\]{};':\"\\|,.<>/?]", password):
        errors.append("Password must contain at least one special character")

    return errors

def validate_email(email):
    if not re.match(r"^[^@]+@[^@]+\.[^@]+$", email):
        return "Please enter a valid email address"

    return None
