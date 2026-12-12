COMMON_PASSWORDS = ["123456789101112", "password1234", "111111111", "222222222"]
RESERVED_USERNAMES = ["admin", "root", "test"]


def check_username(username, taken):
    """Returns an error message, or None if the username is OK."""
    if len(username) < 3 or len(username) > 20:
        return "Username must be between 3 and 20 characters."
    if not username.replace("_", "").isalnum():
        return "Username can only contain letters, numbers and _"
    if username.lower() in RESERVED_USERNAMES or taken:
        return "This username is already taken."
    return None


def check_password(password, username):
    """Returns (score, list of what is missing)."""
    if password.lower() in COMMON_PASSWORDS:
        return 0, ["Very dangerous! This password is too common."]
    if username.lower() in password.lower():
        return 0, ["Your password cannot contain your username."]

    score = 0
    missing = []

    if len(password) >= 12:
        score += 1
    else:
        missing.append("Should be at least 12 characters")

    if any(c.isupper() for c in password):
        score += 1
    else:
        missing.append("Add an uppercase letter")

    if any(c.isdigit() for c in password):
        score += 1
    else:
        missing.append("Add a number")

    if any(not c.isalnum() for c in password):
        score += 1
    else:
        missing.append("Add a special character (!@#)")

    return score, missing