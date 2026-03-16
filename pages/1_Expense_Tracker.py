"""
1_Expense_Tracker.py – Ausgaben hinzufügen, bearbeiten, löschen
Personal Budget Tracker
"""

import streamlit as st
import pandas as pd
from datetime import date
from database import (
    get_all_expenses, add_expense, delete_expense, 
    get_category_names, refresh_monthly_summary
)
from utils.exchange_rates import get_exchange_rate, MOCK_RATES

st.set_page_config(page_title="Ausgaben-Tracker", page_icon="💸", layout="wide")

st.title("💸 Ausgaben verwalten")

# --- SIDEBAR: Neue Ausgabe ---
st.sidebar.header("Neue Ausgabe erfassen")
with st.sidebar.form("expense_form", clear_on_submit=True):
    amount = st.number_input("Betrag", min_value=0.01, step=1.00, format="%.2f")
    currency = st.selectbox("Währung", list(MOCK_RATES.keys()))
    
    categories = get_category_names()
    if not categories:
        categories = ["Sonstiges"]
    category = st.selectbox("Kategorie", categories)
    
    description = st.text_input("Beschreibung (optional)")
    expense_date = st.date_input("Datum", date.today())
    
    submit = st.form_submit_button("Ausgabe hinzufügen")
    
    if submit:
        # Währung umrechnen
        rate = get_exchange_rate(currency, "CHF")
        amount_chf = amount * rate
        
        # In die DB einfügen
        add_expense(
            amount=amount,
            category=category,
            description=description,
            expense_date=expense_date.strftime("%Y-%m-%d"),
            currency=currency,
            amount_chf=amount_chf
        )
        refresh_monthly_summary()
        st.sidebar.success(f"Erfolgreich hinzugefügt: {amount_chf:.2f} CHF")
        st.rerun()

# --- MAIN: Filter & Tabelle ---
st.subheader("Alle Ausgaben")

col1, col2, col3 = st.columns(3)
with col1:
    filter_cat = st.selectbox("Filtern nach Kategorie", ["Alle"] + categories)
with col2:
    start_date = st.date_input("Von Datum", date.today().replace(month=max(1, date.today().month-3)))
with col3:
    end_date = st.date_input("Bis Datum", date.today())

# Daten abrufen
df = get_all_expenses(
    category=filter_cat if filter_cat != "Alle" else None,
    start_date=start_date.strftime("%Y-%m-%d"),
    end_date=end_date.strftime("%Y-%m-%d")
)

if df.empty:
    st.info("Keine Ausgaben in diesem Zeitraum gefunden.")
else:
    # Tabelle anzeigen
    display_df = df[['id', 'expense_date', 'category', 'description', 'amount', 'currency', 'amount_chf']].copy()
    display_df.columns = ['ID', 'Datum', 'Kategorie', 'Beschreibung', 'Betrag', 'Währung', 'Betrag (CHF)']
    
    st.dataframe(
        display_df,
        column_config={
            "ID": None, # ID verstecken
            "Betrag (CHF)": st.column_config.NumberColumn(format="%.2f CHF")
        },
        use_container_width=True,
        hide_index=True
    )
    
    # Löschen-Funktion
    st.markdown("---")
    st.subheader("Ausgabe löschen")
    del_col1, del_col2 = st.columns([1, 3])
    with del_col1:
        expense_id_to_delete = st.selectbox("ID zum Löschen auswählen", df['id'].tolist())
    with del_col2:
        st.write("") # Padding
        st.write("")
        if st.button("Löschen unwiderruflich ausführen", type="primary"):
            delete_expense(expense_id_to_delete)
            refresh_monthly_summary()
            st.success(f"Ausgabe mit ID {expense_id_to_delete} gelöscht.")
            st.rerun()
