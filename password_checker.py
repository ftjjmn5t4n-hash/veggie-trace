import sqlite3
import hashlib

# --- Database ---
conn = sqlite3.connect("users.db")
cursor = conn.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        username TEXT PRIMARY KEY,
        password_hash TEXT NOT NULL
    )
""")

common_passwords = ["123456789101112", "password1234", "111111111", "222222222"]
reserved_usernames = ["admin", "root", "test"]

print("=== Create an Account ===")
username = input("Create a username: ")
password = input("Create a password: ")

cursor.execute("SELECT username FROM users WHERE username = ?", (username.lower(),))
username_taken = cursor.fetchone() is not None

# --- username ---
if len(username) < 3 or len(username) > 20:
    print("Username must be between 3 and 20 characters.")
elif not username.replace("_", "").isalnum():
    print("Username can only contain letters, numbers and _")
elif username.lower() in reserved_usernames or username_taken:
    print("This username is already taken.")

# --- Password ---
elif password.lower() in common_passwords:
    print("Very dangerous! This password is too common.")
elif username.lower() in password.lower():
    print("Your password cannot contain your username.")
else:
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

    print(f"Score: {score}/4")
    for m in missing:
        print("-", m)

    # --- Save the account ---
    if score == 4:
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username.lower(), password_hash)
        )
        conn.commit()
        print(f"Account created successfully! Welcome, {username}!")
    else:
        print("Password is too weak. Please try again.")

conn.close()
  