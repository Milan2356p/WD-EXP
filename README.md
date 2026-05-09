# Springfield Alumni Portal — Setup & Run Guide

## Project Structure
```
alumni_portal/
├── app.py              ← Flask backend (all routes)
├── setup_db.py         ← Run once to create the database
├── requirements.txt    ← Python dependencies
├── alumni.db           ← Created automatically on first run
├── static/
│   └── css/
│       └── style.css   ← All styling (navy + gold theme)
└── templates/
    ├── base.html       ← Shared navbar + footer
    ├── home.html       ← Home page with live stats
    ├── register.html   ← Alumni registration form
    ├── gallery.html    ← Event gallery with filters
    ├── donate.html     ← Donation form + recent donors
    └── news.html       ← News feed with search
```

---

## Step-by-Step Setup

### Step 1 — Make sure Python is installed
```bash
python --version    # should be 3.8+
```

### Step 2 — Navigate to the project folder
```bash
cd alumni_portal
```

### Step 3 — (Optional) Create a virtual environment
```bash
python -m venv venv

# Activate it:
# Windows:
venv\Scripts\activate
# Mac / Linux:
source venv/bin/activate
```

### Step 4 — Install Flask
```bash
pip install -r requirements.txt
```

### Step 5 — Run the app
```bash
python app.py
```

The database is created automatically on first run.

### Step 6 — Open in browser
```
http://127.0.0.1:5000
```

---

## Database Details

**File:** `alumni.db` (SQLite, created automatically)

**Tables:**

| Table | Columns |
|-------|---------|
| Alumni | id, name, email, graduation_year, program, city, linkedin |
| Donations | id, name, email, amount, date |

To inspect the database manually:
```bash
sqlite3 alumni.db
.tables
SELECT * FROM Alumni;
SELECT * FROM Donations;
.quit
```

---

## Pages

| URL | Page | Description |
|-----|------|-------------|
| `/` | Home | Live stats: alumni count, total raised, donors |
| `/register` | Registration | Form saves to Alumni table, redirects to Home |
| `/gallery` | Gallery | Static event cards with category filter |
| `/donate` | Donate | Form saves to Donations, shows last 5 donors |
| `/news` | News | Static articles with search + tag filter |

---

## Troubleshooting

- **Port already in use?** Change `app.run(debug=True)` to `app.run(port=5001, debug=True)`
- **ModuleNotFoundError: flask?** Run `pip install flask`
- **Email already registered?** Each email must be unique in the Alumni table.
