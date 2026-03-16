"""
init_db.py – Datenbankschema erstellen und Beispieldaten einfügen
Personal Budget Tracker – Smart Spending Insights
"""

import sqlite3
import os
import random
from datetime import date, timedelta
from database import DB_PATH, get_connection

# ─────────────────────────────────────────────────────────────
# SCHEMA
# ─────────────────────────────────────────────────────────────

SCHEMA = """
CREATE TABLE IF NOT EXISTS categories (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    name      TEXT    NOT NULL UNIQUE,
    icon      TEXT    DEFAULT '💰',
    color     TEXT    DEFAULT '#6C63FF'
);

CREATE TABLE IF NOT EXISTS expenses (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    amount       REAL    NOT NULL,
    category     TEXT    NOT NULL,
    description  TEXT    DEFAULT '',
    expense_date TEXT    NOT NULL,
    currency     TEXT    DEFAULT 'CHF',
    amount_chf   REAL    NOT NULL,
    created_at   TEXT    DEFAULT CURRENT_TIMESTAMP,
    updated_at   TEXT    DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS monthly_summary (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    year             INTEGER NOT NULL,
    month            INTEGER NOT NULL,
    total_amount     REAL    DEFAULT 0,
    num_transactions INTEGER DEFAULT 0,
    avg_amount       REAL    DEFAULT 0,
    UNIQUE(year, month)
);

CREATE TABLE IF NOT EXISTS budgets (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    category      TEXT    NOT NULL,
    budget_amount REAL    NOT NULL,
    year          INTEGER NOT NULL,
    month         INTEGER NOT NULL,
    UNIQUE(category, year, month)
);

CREATE TABLE IF NOT EXISTS predictions (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    year             INTEGER NOT NULL,
    month            INTEGER NOT NULL,
    predicted_amount REAL    NOT NULL,
    model_name       TEXT    DEFAULT 'RandomForest',
    mae              REAL    DEFAULT 0,
    created_at       TEXT    DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(year, month)
);
"""

# ─────────────────────────────────────────────────────────────
# STANDARD-KATEGORIEN
# ─────────────────────────────────────────────────────────────

DEFAULT_CATEGORIES = [
    ("Wohnen",        "🏠", "#FF6B6B"),
    ("Lebensmittel",  "🛒", "#4ECDC4"),
    ("Transport",     "🚗", "#45B7D1"),
    ("Freizeit",      "🎭", "#96CEB4"),
    ("Gesundheit",    "💊", "#FFEAA7"),
    ("Kleidung",      "👗", "#DDA0DD"),
    ("Bildung",       "📚", "#98D8C8"),
    ("Elektronik",    "💻", "#F7DC6F"),
    ("Restaurant",    "🍽️", "#E8A87C"),
    ("Reisen",        "✈️", "#85C1E9"),
    ("Sport",         "⚽", "#82E0AA"),
    ("Sonstiges",     "📦", "#AEB6BF"),
]

# ─────────────────────────────────────────────────────────────
# BEISPIELDATEN (12 Monate historische Ausgaben)
# ─────────────────────────────────────────────────────────────

CATEGORY_SPENDING_PROFILES = {
    "Wohnen":        (1200, 100),   # (Mittelwert, Streuung)
    "Lebensmittel":  (450,  80),
    "Transport":     (200,  60),
    "Freizeit":      (180,  70),
    "Gesundheit":    (80,   50),
    "Kleidung":      (100,  90),
    "Bildung":       (60,   40),
    "Elektronik":    (50,   80),
    "Restaurant":    (150,  60),
    "Reisen":        (200,  300),
    "Sport":         (70,   30),
    "Sonstiges":     (90,   50),
}

SAMPLE_DESCRIPTIONS = {
    "Wohnen":        ["Miete", "Nebenkosten", "Internet", "Versicherung"],
    "Lebensmittel":  ["Migros", "Coop", "Lidl", "Aldi", "Wocheneinkauf"],
    "Transport":     ["Monatsabo SBB", "Benzin", "Parkgebühren", "Uber"],
    "Freizeit":      ["Kino", "Konzert", "Netflix", "Spotify", "Museum"],
    "Gesundheit":    ["Apotheke", "Arzt", "Zahnarzt", "Fitnessstudio"],
    "Kleidung":      ["Zara", "H&M", "Online-Shop", "Schuhe"],
    "Bildung":       ["Bücher", "Online-Kurs", "Studienmaterial"],
    "Elektronik":    ["Zubehör", "App", "Software-Lizenz"],
    "Restaurant":    ["McDonald's", "Restaurant", "Café", "Takeaway"],
    "Reisen":        ["Flug", "Hotel", "Airbnb", "Zugticket"],
    "Sport":         ["Sportartikel", "Vereinsbeitrag", "Kursgebühr"],
    "Sonstiges":     ["Diverse", "Geschenke", "Post", "Bank"],
}


def generate_sample_expenses(months_back: int = 14) -> list[tuple]:
    """Erzeugt realistische Beispieldaten für die letzten N Monate."""
    rows = []
    today = date.today()

    for m in range(months_back, 0, -1):
        # Ziel-Monat berechnen
        target_month = today.month - m
        target_year = today.year
        while target_month <= 0:
            target_month += 12
            target_year -= 1

        for cat, (mean, std) in CATEGORY_SPENDING_PROFILES.items():
            # Reisen nur gelegentlich (ca. jedes 3. Monat)
            if cat == "Reisen" and random.random() > 0.35:
                continue

            # Anzahl Transaktionen pro Kategorie/Monat
            num_tx = random.randint(1, 4) if cat not in ("Wohnen",) else 1

            for _ in range(num_tx):
                amount = max(5.0, round(random.gauss(mean / num_tx, std * 0.4), 2))
                day = random.randint(1, 28)
                tx_date = f"{target_year}-{target_month:02d}-{day:02d}"
                desc = random.choice(SAMPLE_DESCRIPTIONS[cat])
                rows.append((amount, cat, desc, tx_date, "CHF", amount))

    return rows


# ─────────────────────────────────────────────────────────────
# INITIALISIERUNG
# ─────────────────────────────────────────────────────────────

def init_db(seed_sample_data: bool = True) -> None:
    """
    Datenbank initialisieren:
    - Verzeichnis erstellen falls nötig
    - Schema anlegen
    - Standardkategorien einfügen
    - Optionale Beispieldaten einfügen
    """
    # Verzeichnis sicherstellen
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    with get_connection() as conn:
        # Schema erstellen
        conn.executescript(SCHEMA)

        # Kategorien einfügen
        conn.executemany(
            "INSERT OR IGNORE INTO categories (name, icon, color) VALUES (?, ?, ?)",
            DEFAULT_CATEGORIES,
        )

        # Beispieldaten nur einfügen wenn Tabelle leer ist
        if seed_sample_data:
            count = conn.execute("SELECT COUNT(*) FROM expenses").fetchone()[0]
            if count == 0:
                sample = generate_sample_expenses(14)
                conn.executemany(
                    """INSERT INTO expenses
                       (amount, category, description, expense_date, currency, amount_chf)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    sample,
                )

        # Monatliche Zusammenfassung aktualisieren
        conn.execute("DELETE FROM monthly_summary")
        conn.execute(
            """INSERT INTO monthly_summary (year, month, total_amount, num_transactions, avg_amount)
               SELECT
                   CAST(strftime('%Y', expense_date) AS INTEGER),
                   CAST(strftime('%m', expense_date) AS INTEGER),
                   SUM(amount_chf),
                   COUNT(*),
                   AVG(amount_chf)
               FROM expenses
               GROUP BY strftime('%Y', expense_date), strftime('%m', expense_date)"""
        )

        # Standard-Budgets für aktuellen Monat
        from datetime import datetime
        now = datetime.now()
        for cat, (mean, _) in CATEGORY_SPENDING_PROFILES.items():
            conn.execute(
                """INSERT OR IGNORE INTO budgets (category, budget_amount, year, month)
                   VALUES (?, ?, ?, ?)""",
                (cat, round(mean * 1.1), now.year, now.month),
            )

    print(f"✅ Datenbank erfolgreich initialisiert: {DB_PATH}")


if __name__ == "__main__":
    init_db(seed_sample_data=True)
    print("Datenbank bereit.")
