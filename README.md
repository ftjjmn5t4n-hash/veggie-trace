# Veggie Trace
A farm-to-shelf tracker for fruit and vegetable batches.

Fruit and vegetable distributors in Romania often want to work with bigger retail chains.
These chains usually ask: where did this batch come from, was it kept cold, and how much
was wasted? I built this project to see how a simple tool could answer these questions.

## What it does
- Every batch gets a QR code. When you scan it, you see the full story of the batch:
  harvest, dispatch, warehouse arrival and delivery, with time and place.
- Farmers, warehouse staff and markets log in with their own accounts.
- Each scan is saved under the logged-in user, so nobody can record a step in someone else's name.
- Farmers can add new batches from the website, and the QR code is created automatically.
- A dashboard shows two KPIs: waste % and cold-chain compliance (0–8 °C).

## Security
- Passwords are stored as hashes, never as plain text.
- Password rules come from my earlier Password Strength Checker project.
- All SQL queries use parameters to prevent SQL injection.
- Page templates escape user input to prevent XSS.

## Built with
Python, Flask, SQLite, HTML (Jinja templates)

## How to run it
    pip install -r requirements.txt
    sqlite3 test.db < traceability_schema.sql
    python3 create_user.py
    python3 app.py

Then open http://127.0.0.1:5000

## What I learned
This was my first Flask project. I learned how to use SQL joins in a real application,
how login and sessions work, and how to protect an app against SQL injection and XSS.
I also learned a lot from debugging my own mistakes along the way.

## Next steps
- On-time delivery KPI
- Deploying the app online so the QR codes work on a phone
- Temperature chart for each batch
