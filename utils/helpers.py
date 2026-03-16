"""
helpers.py – Hilfsfunktionen für die UI (z.B. Formatierung)
Personal Budget Tracker
"""

def format_currency(amount: float, currency: str = "CHF") -> str:
    """Formatiert einen Betrag als Währung."""
    return f"{amount:,.2f} {currency}".replace(",", "temp").replace(".", ",").replace("temp", "'")

def get_month_name(month_num: int) -> str:
    """Konvertiert Monatsnummer in Monatsname."""
    months = [
        "Januar", "Februar", "März", "April", "Mai", "Juni",
        "Juli", "August", "September", "Oktober", "November", "Dezember"
    ]
    if 1 <= month_num <= 12:
        return months[month_num - 1]
    return str(month_num)

def highlight_anomaly(val: float, threshold: float) -> str:
    """CSS-Styling für Anomalien in DataFrames."""
    if val > threshold:
        return 'color: #FF6B6B; font-weight: bold;'
    return ''
