"""
exchange_rates.py – Mock/API Integration für Wechselkurse
Personal Budget Tracker
"""

import requests
import datetime
import streamlit as st

# Cache: Währung -> Kurs (Basis CHF)
MOCK_RATES = {
    "CHF": 1.0,
    "EUR": 0.95,  # 1 EUR = 0.95 CHF
    "USD": 0.88,  # 1 USD = 0.88 CHF
    "GBP": 1.10,  # 1 GBP = 1.10 CHF
}

@st.cache_data(ttl=86400) # Cache für 24 Stunden
def get_exchange_rate(from_currency: str, to_currency: str = "CHF") -> float:
    """
    Holt den aktuellen Wechselkurs. 
    Verwendet MOCK_RATES als Fallback, falls die API nicht erreichbar ist (was bei kostenlosen APIs oft passiert).
    """
    if from_currency == to_currency:
        return 1.0
        
    # Versuche API-Aufruf (Optional, hier aus Stabilitätsgründen mit Mock-Daten als primärem Fallback)
    try:
        # Hinweis: exchangerate.host erfordert neuerdings einen API-Key. 
        # Wir verwenden open.er-api.com als kostenlose Alternative.
        url = f"https://open.er-api.com/v6/latest/{from_currency}"
        response = requests.get(url, timeout=3)
        if response.status_code == 200:
            data = response.json()
            if data["result"] == "success" and to_currency in data["rates"]:
                return float(data["rates"][to_currency])
    except Exception as e:
        pass # API-Fehler ignorieren und Dummy-Daten nutzen
        
    # Fallback auf Mock-Daten
    rate_to_chf = MOCK_RATES.get(from_currency, 1.0)
    
    if to_currency == "CHF":
        return rate_to_chf
        
    return 1.0 # Default, falls unsupported
    
def convert_to_chf(amount: float, currency: str) -> float:
    """Konvertiert einen Betrag in CHF."""
    rate = get_exchange_rate(currency, "CHF")
    return amount * rate
