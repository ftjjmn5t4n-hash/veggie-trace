import os
import io
import sqlite3
from datetime import datetime
from flask import Flask, render_template, abort, request, redirect, session, send_file
from werkzeug.security import check_password_hash
import qrcode

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-key")

STEPS = ["harvest", "dispatch", "warehouse_arrival", "delivered"]


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/batches")
def batches():
    db = sqlite3.connect("test.db")
    rows = db.execute("SELECT id, product, quantity_kg FROM batches").fetchall()
    db.close()
    return render_template("batches.html", batches=rows)


@app.route("/users")
def users():
    db = sqlite3.connect("test.db")
    rows = db.execute("SELECT username, role, company FROM users").fetchall()
    db.close()
    return render_template("users.html", users=rows)


@app.route("/batch/<batch_id>")
def batch_story(batch_id):
    db = sqlite3.connect("test.db")
    db.row_factory = sqlite3.Row

    batch = db.execute(
        "SELECT * FROM batches WHERE id = ?", (batch_id,)
    ).fetchone()

    if batch is None:
        db.close()
        abort(404)

    events = db.execute("""
        SELECT events.step, events.timestamp, events.location, users.company
        FROM events
        JOIN users ON users.id = events.user_id
        WHERE events.batch_id = ?
        ORDER BY events.timestamp
    """, (batch_id,)).fetchall()

    db.close()
    return render_template("batch.html", batch=batch, events=events)


@app.route("/qr/<batch_id>")
def qr(batch_id):
    link = request.host_url + "batch/" + batch_id
    img = qrcode.make(link)

    buffer = io.BytesIO()
    img.save(buffer)
    buffer.seek(0)
    return send_file(buffer, mimetype="image/png")


@app.route("/add_batch", methods=["GET", "POST"])
def add_batch():
    if session.get("role") != "farmer":
        return redirect("/login")

    db = sqlite3.connect("test.db")

    if request.method == "POST":
        product = request.form["product"]
        quantity = float(request.form["quantity_kg"])
        harvest_date = request.form["harvest_date"]
        promised_date = request.form["promised_date"]
        key_account_id = request.form["key_account_id"]

        if quantity <= 0:
            db.close()
            abort(400)

        farm = db.execute(
            "SELECT company FROM users WHERE id = ?", (session["user_id"],)
        ).fetchone()[0]

        count = db.execute("SELECT COUNT(*) FROM batches").fetchone()[0]
        new_id = f"B-{count + 1:04d}"

        db.execute(
            "INSERT INTO batches (id, product, farm, quantity_kg, harvest_date, promised_date, key_account_id) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (new_id, product, farm, quantity, harvest_date, promised_date, key_account_id)
        )
        db.commit()
        db.close()
        return redirect(f"/batch/{new_id}")

    markets = db.execute(
        "SELECT id, company FROM users WHERE role = 'key_account'"
    ).fetchall()
    db.close()
    return render_template("add_batch.html", markets=markets)


@app.route("/scan/<batch_id>", methods=["GET", "POST"])
def scan(batch_id):
    if "user_id" not in session:
        return redirect("/login")

    db = sqlite3.connect("test.db")
    db.row_factory = sqlite3.Row

    batch = db.execute(
        "SELECT * FROM batches WHERE id = ?", (batch_id,)
    ).fetchone()
    if batch is None:
        db.close()
        abort(404)

    if request.method == "POST":
        step = request.form["step"]
        location = request.form["location"]
        user_id = session["user_id"]

        if step not in STEPS:
            db.close()
            abort(400)

        db.execute(
            "INSERT INTO events (batch_id, step, user_id, timestamp, location) "
            "VALUES (?, ?, ?, ?, ?)",
            (batch_id, step, user_id, datetime.now().isoformat(timespec="minutes"), location)
        )
        db.commit()
        db.close()
        return redirect(f"/batch/{batch_id}")

    db.close()
    return render_template("scan.html", batch=batch, steps=STEPS)


@app.route("/dashboard")
def dashboard():
    db = sqlite3.connect("test.db")

    total_kg = db.execute("SELECT SUM(quantity_kg) FROM batches").fetchone()[0] or 0
    waste_kg = db.execute("SELECT SUM(kg) FROM waste").fetchone()[0] or 0

    all_temps = db.execute("SELECT COUNT(*) FROM temperature_readings").fetchone()[0]
    good_temps = db.execute(
        "SELECT COUNT(*) FROM temperature_readings WHERE temp_c BETWEEN 0 AND 8"
    ).fetchone()[0]

    db.close()

    waste_percent = round(waste_kg / total_kg * 100, 1) if total_kg > 0 else 0
    cold_chain_percent = round(good_temps / all_temps * 100, 1) if all_temps > 0 else 0

    return render_template(
        "dashboard.html",
        waste_percent=waste_percent,
        cold_chain_percent=cold_chain_percent
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = sqlite3.connect("test.db")
        user = db.execute(
            "SELECT id, password_hash, role FROM users WHERE username = ?",
            (username,)
        ).fetchone()
        db.close()

        if user and check_password_hash(user[1], password):
            session["user_id"] = user[0]
            session["username"] = username
            session["role"] = user[2]
            return redirect("/")

        error = "Wrong username or password"

    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)