"""
database.py – Datenbankverbindung und CRUD-Hilfsfunktionen
Personal Budget Tracker – Smart Spending Insights
"""

import sqlite3
import os
import pandas as pd
from datetime import datetime, date

# Pfad zur SQLite-Datenbank
DB_PATH = os.path.join(os.path.dirname(__file__), "data", "budget_tracker.db")


def get_connection() -> sqlite3.Connection:
    """Gibt eine Datenbankverbindung zurück (mit Row-Factory für dict-ähnlichen Zugriff)."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# ─────────────────────────────────────────────────────────────
# KATEGORIEN
# ─────────────────────────────────────────────────────────────

def get_all_categories() -> pd.DataFrame:
    """Gibt alle Kategorien als DataFrame zurück."""
    with get_connection() as conn:
        df = pd.read_sql_query("SELECT * FROM categories ORDER BY name", conn)
    return df


def get_category_names() -> list[str]:
    """Gibt eine Liste aller Kategorienamen zurück."""
    df = get_all_categories()
    return df["name"].tolist() if not df.empty else []


def add_category(name: str, icon: str = "💰", color: str = "#6C63FF") -> None:
    """Neue Kategorie hinzufügen."""
    with get_connection() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO categories (name, icon, color) VALUES (?, ?, ?)",
            (name, icon, color),
        )


# ─────────────────────────────────────────────────────────────
# AUSGABEN
# ─────────────────────────────────────────────────────────────

def add_expense(
    amount: float,
    category: str,
    description: str,
    expense_date: str,
    currency: str = "CHF",
    amount_chf: float | None = None,
) -> int:
    """Neue Ausgabe einfügen; gibt die neue ID zurück."""
    if amount_chf is None:
        amount_chf = amount
    with get_connection() as conn:
        cursor = conn.execute(
            """INSERT INTO expenses
               (amount, category, description, expense_date, currency, amount_chf)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (amount, category, description, expense_date, currency, amount_chf),
        )
        return cursor.lastrowid


def get_all_expenses(
    category: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
) -> pd.DataFrame:
    """Gibt alle Ausgaben als DataFrame zurück, optional gefiltert."""
    query = "SELECT * FROM expenses WHERE 1=1"
    params: list = []

    if category and category != "Alle":
        query += " AND category = ?"
        params.append(category)
    if start_date:
        query += " AND expense_date >= ?"
        params.append(start_date)
    if end_date:
        query += " AND expense_date <= ?"
        params.append(end_date)

    query += " ORDER BY expense_date DESC"

    with get_connection() as conn:
        df = pd.read_sql_query(query, conn, params=params)
    return df


def update_expense(
    expense_id: int,
    amount: float,
    category: str,
    description: str,
    expense_date: str,
    currency: str,
    amount_chf: float,
) -> None:
    """Bestehende Ausgabe aktualisieren."""
    with get_connection() as conn:
        conn.execute(
            """UPDATE expenses
               SET amount=?, category=?, description=?, expense_date=?,
                   currency=?, amount_chf=?, updated_at=CURRENT_TIMESTAMP
               WHERE id=?""",
            (amount, category, description, expense_date, currency, amount_chf, expense_id),
        )


def delete_expense(expense_id: int) -> None:
    """Ausgabe löschen."""
    with get_connection() as conn:
        conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))


def get_expense_by_id(expense_id: int) -> dict | None:
    """Einzelne Ausgabe anhand ihrer ID abrufen."""
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM expenses WHERE id = ?", (expense_id,)).fetchone()
    return dict(row) if row else None


# ─────────────────────────────────────────────────────────────
# MONATSZUSAMMENFASSUNGEN
# ─────────────────────────────────────────────────────────────

def get_monthly_summary() -> pd.DataFrame:
    """Monatliche Gesamtausgaben aus der Hilfstabelle abrufen."""
    with get_connection() as conn:
        df = pd.read_sql_query(
            "SELECT * FROM monthly_summary ORDER BY year DESC, month DESC", conn
        )
    return df


def refresh_monthly_summary() -> None:
    """Monatliche Zusammenfassung aus den Rohdaten neu berechnen und speichern."""
    with get_connection() as conn:
        conn.execute("DELETE FROM monthly_summary")
        conn.execute(
            """INSERT INTO monthly_summary (year, month, total_amount, num_transactions, avg_amount)
               SELECT
                   CAST(strftime('%Y', expense_date) AS INTEGER) AS year,
                   CAST(strftime('%m', expense_date) AS INTEGER) AS month,
                   SUM(amount_chf) AS total_amount,
                   COUNT(*) AS num_transactions,
                   AVG(amount_chf) AS avg_amount
               FROM expenses
               GROUP BY year, month"""
        )


# ─────────────────────────────────────────────────────────────
# BUDGETS
# ─────────────────────────────────────────────────────────────

def get_budgets(year: int, month: int) -> pd.DataFrame:
    """Budgets für einen bestimmten Monat abrufen."""
    with get_connection() as conn:
        df = pd.read_sql_query(
            "SELECT * FROM budgets WHERE year=? AND month=?", conn, params=(year, month)
        )
    return df


def set_budget(category: str, amount: float, year: int, month: int) -> None:
    """Budget für eine Kategorie und einen Monat setzen (einfügen oder aktualisieren)."""
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO budgets (category, budget_amount, year, month)
               VALUES (?, ?, ?, ?)
               ON CONFLICT(category, year, month) DO UPDATE SET budget_amount=excluded.budget_amount""",
            (category, amount, year, month),
        )


def get_budget_vs_actual(year: int, month: int) -> pd.DataFrame:
    """Budget vs. tatsächliche Ausgaben für einen Monat vergleichen."""
    # Tatsächliche Ausgaben dieses Monats
    month_str = f"{year}-{month:02d}"
    with get_connection() as conn:
        actual = pd.read_sql_query(
            """SELECT category, SUM(amount_chf) AS actual
               FROM expenses
               WHERE strftime('%Y-%m', expense_date) = ?
               GROUP BY category""",
            conn,
            params=(month_str,),
        )
        budgets = pd.read_sql_query(
            "SELECT category, budget_amount AS budget FROM budgets WHERE year=? AND month=?",
            conn,
            params=(year, month),
        )

    if budgets.empty:
        return pd.DataFrame(columns=["category", "budget", "actual"])

    merged = budgets.merge(actual, on="category", how="left")
    merged["actual"] = merged["actual"].fillna(0)
    return merged


# ─────────────────────────────────────────────────────────────
# VORHERSAGEN
# ─────────────────────────────────────────────────────────────

def save_prediction(year: int, month: int, predicted_amount: float, model_name: str, mae: float) -> None:
    """ML-Vorhersage speichern."""
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO predictions (year, month, predicted_amount, model_name, mae)
               VALUES (?, ?, ?, ?, ?)
               ON CONFLICT(year, month) DO UPDATE SET
                   predicted_amount=excluded.predicted_amount,
                   model_name=excluded.model_name,
                   mae=excluded.mae,
                   created_at=CURRENT_TIMESTAMP""",
            (year, month, predicted_amount, model_name, mae),
        )


def get_predictions() -> pd.DataFrame:
    """Alle gespeicherten Vorhersagen abrufen."""
    with get_connection() as conn:
        df = pd.read_sql_query(
            "SELECT * FROM predictions ORDER BY year, month", conn
        )
    return df


# ─────────────────────────────────────────────────────────────
# STATISTIKEN (für Dashboard)
# ─────────────────────────────────────────────────────────────

def get_kpi_stats() -> dict:
    """Wichtige Kennzahlen für das Dashboard berechnen."""
    with get_connection() as conn:
        total = conn.execute("SELECT COALESCE(SUM(amount_chf), 0) FROM expenses").fetchone()[0]
        current_month = datetime.now().strftime("%Y-%m")
        this_month = conn.execute(
            """SELECT COALESCE(SUM(amount_chf), 0) FROM expenses
               WHERE strftime('%Y-%m', expense_date) = ?""",
            (current_month,),
        ).fetchone()[0]
        last_month_date = date.today().replace(day=1)
        last_month = (
            last_month_date.replace(month=last_month_date.month - 1)
            if last_month_date.month > 1
            else last_month_date.replace(year=last_month_date.year - 1, month=12)
        )
        last_month_str = last_month.strftime("%Y-%m")
        prev_month = conn.execute(
            """SELECT COALESCE(SUM(amount_chf), 0) FROM expenses
               WHERE strftime('%Y-%m', expense_date) = ?""",
            (last_month_str,),
        ).fetchone()[0]
        num_transactions = conn.execute("SELECT COUNT(*) FROM expenses").fetchone()[0]
        top_category = conn.execute(
            """SELECT category, SUM(amount_chf) AS total
               FROM expenses GROUP BY category ORDER BY total DESC LIMIT 1"""
        ).fetchone()

    return {
        "total_expenses": total,
        "this_month": this_month,
        "prev_month": prev_month,
        "num_transactions": num_transactions,
        "top_category": top_category["category"] if top_category else "–",
        "top_category_amount": top_category["total"] if top_category else 0,
    }
