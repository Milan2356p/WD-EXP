"""
setup_db.py — Run this once to create the alumni.db database and tables.
Usage: python setup_db.py
"""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "alumni.db")

conn = sqlite3.connect(DB_PATH)
cur  = conn.cursor()

# ── Alumni table ────────────────────────────────────────────
cur.execute("""
    CREATE TABLE IF NOT EXISTS Alumni (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        name            TEXT    NOT NULL,
        email           TEXT    NOT NULL UNIQUE,
        graduation_year INTEGER NOT NULL,
        program         TEXT    NOT NULL,
        city            TEXT    NOT NULL,
        linkedin        TEXT
    )
""")

# ── Donations table ─────────────────────────────────────────
cur.execute("""
    CREATE TABLE IF NOT EXISTS Donations (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        name       TEXT    NOT NULL,
        email      TEXT    NOT NULL,
        amount     REAL    NOT NULL,
        date       TEXT    NOT NULL,
        payment_id TEXT
    )
""")

conn.commit()
conn.close()
print("✅  alumni.db created successfully with Alumni and Donations tables.")
