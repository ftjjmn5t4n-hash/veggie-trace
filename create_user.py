import sqlite3
from getpass import getpass
from werkzeug.security import generate_password_hash
from password_rules import check_username, check_password

db = sqlite3.connect("test.db")

print("=== Create an Account ===")
username = input("Create a username: ").strip()
role = input("Role (farmer / warehouse / key_account): ").strip()
company = input("Company name: ").strip()
password = getpass("Create a password: ")

taken = db.execute(
    "SELECT id FROM users WHERE username = ?", (username.lower(),)
).fetchone() is not None

error = check_username(username, taken)

if error:
    print(error)
elif role not in ("farmer", "warehouse", "key_account"):
    print("Role must be farmer, warehouse or key_account.")
else:
    score, missing = check_password(password, username)
    print(f"Score: {score}/4")
    for m in missing:
        print("-", m)

    if score == 4:
        db.execute(
            "INSERT INTO users (username, password_hash, role, company) VALUES (?, ?, ?, ?)",
            (username.lower(), generate_password_hash(password), role, company)
        )
        db.commit()
        print(f"Account created successfully! Welcome, {username}!")
    else:
        print("Password is too weak. Please try again.")

db.close()