DROP TABLE IF EXISTS temperature_readings;
DROP TABLE IF EXISTS events;
DROP TABLE IF EXISTS waste;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS batches;

CREATE TABLE users (
   id INTEGER PRIMARY KEY AUTOINCREMENT,
   username TEXT NOT NULL UNIQUE,
   password_hash TEXT NOT NULL,
   role TEXT NOT NULL CHECK (role IN ('farmer' , 'warehouse' , 'key_account')),
   company TEXT NOT NULL );

   CREATE TABLE batches (
    id TEXT PRIMARY KEY,
    product TEXT NOT NULL ,
    farm TEXT NOT NULL ,
    promised_date TEXT NOT NULL ,
    quantity_kg REAL NOT NULL CHECK (quantity_kg > 0),
    harvest_date TEXT NOT NULL ,
    key_account_id INTEGER NOT NULL REFERENCES users(id));

CREATE TABLE events (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    batch_id  TEXT NOT NULL REFERENCES batches(id),
    step      TEXT NOT NULL CHECK (step IN ('harvest', 'dispatch', 'warehouse_arrival', 'delivered')),
    user_id   INTEGER NOT NULL REFERENCES users(id),
    timestamp TEXT NOT NULL,
    location  TEXT
);
CREATE TABLE temperature_readings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    batch_id TEXT NOT NULL references batches(id),
    timestamp TEXT NOT NULL,
    temp_c REAL NOT NULL );

CREATE TABLE waste (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    batch_id TEXT NOT NULL references batches(id),
    kg REAL NOT NULL CHECK (kg >= 0),
    reason TEXT,
    recorded_at TEXT NOT NULL
);
