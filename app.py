# ============================================================
#  Springfield Alumni Portal — app.py
#  Flask + SQLite backend
# ============================================================

from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os
from datetime import date

app = Flask(__name__)
app.secret_key = "alumni_portal_secret_2024"   # needed for flash messages

DB_PATH = os.path.join(os.path.dirname(__file__), "alumni.db")


# ----------------------------------------------------------
# DATABASE HELPERS
# ----------------------------------------------------------

def get_db():
    """Open a database connection and return it."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row   # rows behave like dicts
    return conn


def init_db():
    """Create tables if they don't exist yet."""
    conn = get_db()
    cur = conn.cursor()

    # ── Alumni table ──────────────────────────────────────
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

    # ── Donations table ───────────────────────────────────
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


# ----------------------------------------------------------
# ROUTES
# ----------------------------------------------------------

# ── Home ──────────────────────────────────────────────────
@app.route("/")
def home():
    conn = get_db()

    # total registered alumni
    alumni_count = conn.execute("SELECT COUNT(*) FROM Alumni").fetchone()[0]

    # total donation amount (sum)
    total_donated = conn.execute("SELECT COALESCE(SUM(amount), 0) FROM Donations").fetchone()[0]

    # number of unique donors
    donor_count = conn.execute("SELECT COUNT(*) FROM Donations").fetchone()[0]

    conn.close()
    return render_template("home.html",
                           alumni_count=alumni_count,
                           total_donated=total_donated,
                           donor_count=donor_count)


# ── Registration ─────────────────────────────────────────
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name            = request.form.get("name", "").strip()
        email           = request.form.get("email", "").strip()
        graduation_year = request.form.get("graduation_year", "").strip()
        program         = request.form.get("program", "").strip()
        city            = request.form.get("city", "").strip()
        linkedin        = request.form.get("linkedin", "").strip()

        # basic validation
        if not all([name, email, graduation_year, program, city]):
            flash("Please fill in all required fields.", "error")
            return redirect(url_for("register"))

        try:
            conn = get_db()
            conn.execute("""
                INSERT INTO Alumni (name, email, graduation_year, program, city, linkedin)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (name, email, int(graduation_year), program, city, linkedin))
            conn.commit()
            conn.close()
            flash(f"Welcome, {name}! You've been registered successfully.", "success")
            return redirect(url_for("home"))
        except sqlite3.IntegrityError:
            flash("This email is already registered.", "error")
            return redirect(url_for("register"))

    return render_template("register.html")


# ── Gallery ───────────────────────────────────────────────
@app.route("/gallery")
def gallery():
    # Gallery data (static — no DB needed)
    events = [
        {"emoji": "🎉", "title": "Alumni Reunion 2023",   "photos": 142, "category": "Reunions"},
        {"emoji": "🏆", "title": "Annual Sports Meet",    "photos": 89,  "category": "Sports Day"},
        {"emoji": "🎭", "title": "Cultural Showcase",     "photos": 210, "category": "Cultural Fest"},
        {"emoji": "🎓", "title": "Graduation Day",        "photos": 167, "category": "Graduation"},
        {"emoji": "🎵", "title": "Music & Arts Fest",     "photos": 95,  "category": "Cultural Fest"},
        {"emoji": "🤝", "title": "Career Connect Fair",   "photos": 58,  "category": "Events"},
    ]
    return render_template("gallery.html", events=events)


# ── Donations ────────────────────────────────────────────
@app.route("/donate", methods=["GET", "POST"])
def donate():
    conn = get_db()

    if request.method == "POST":
        name       = request.form.get("donor_name", "").strip()
        email      = request.form.get("donor_email", "").strip()
        amount     = request.form.get("amount", "0").strip()
        payment_id = request.form.get("razorpay_payment_id", "").strip()

        if not all([name, email, amount]):
            flash("Please fill in all fields.", "error")
        else:
            try:
                conn.execute("""
                    INSERT INTO Donations (name, email, amount, date, payment_id)
                    VALUES (?, ?, ?, ?, ?)
                """, (name, email, float(amount), date.today().isoformat(), payment_id))
                conn.commit()
                flash(f"Thank you, {name}! Your donation of ₹{float(amount):,.0f} has been received. 🙏", "success")
            except Exception as e:
                flash("Something went wrong. Please try again.", "error")

    # stats for the donation page
    total_donated = conn.execute("SELECT COALESCE(SUM(amount), 0) FROM Donations").fetchone()[0]
    donor_count   = conn.execute("SELECT COUNT(*) FROM Donations").fetchone()[0]

    # latest 5 donors
    recent_donors = conn.execute("""
        SELECT name, amount, date FROM Donations
        ORDER BY id DESC LIMIT 5
    """).fetchall()

    conn.close()
    return render_template("donate.html",
                           total_donated=total_donated,
                           donor_count=donor_count,
                           recent_donors=recent_donors)


# ── News ──────────────────────────────────────────────────
@app.route("/news")
def news():
    articles = [
        {
            "tag": "ACHIEVEMENT",
            "date": "March 28, 2025",
            "title": "Dr. Meera Patel ('98) Wins National Science Award",
            "body": "Springfield alumna Dr. Meera Patel has been awarded the prestigious National Science Award for her groundbreaking research in biomedical engineering.",
        },
        {
            "tag": "EVENT",
            "date": "March 15, 2025",
            "title": "Grand Reunion 2025 — Registration Now Open!",
            "body": "Join us this October for our biggest reunion yet. Meet batchmates from every graduating class, enjoy cultural programs, and tour the newly renovated campus.",
        },
        {
            "tag": "CAMPUS NEWS",
            "date": "February 22, 2025",
            "title": "New STEM Lab Inaugurated — Built with Alumni Support",
            "body": "Thanks to generous alumni donations, the school has inaugurated a state-of-the-art STEM laboratory, benefiting over 800 students each year.",
        },
    ]
    upcoming = [
        {"date": "Apr 12", "event": "Webinar: Alumni in Tech"},
        {"date": "May 5",  "event": "Annual Sports Meet"},
        {"date": "Oct 18", "event": "Grand Reunion 2025"},
        {"date": "Nov 2",  "event": "Scholarship Awards"},
    ]
    return render_template("news.html", articles=articles, upcoming=upcoming)


# ----------------------------------------------------------
# ENTRY POINT
# ----------------------------------------------------------
if __name__ == "__main__":
    init_db()            # create tables on first run
    app.run(debug=True)
