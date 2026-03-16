"""
app.py – Hauptdatei & Dashboard
Personal Budget Tracker
"""

import streamlit as st
import pandas as pd
from datetime import datetime

# Page Config muss der erste Streamlit-Befehl sein
st.set_page_config(
    page_title="Budget Tracker - Dashboard",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

from database import get_kpi_stats, get_monthly_summary
from charts import plot_monthly_trend, plot_spending_by_category
from utils.helpers import format_currency

def main():
    st.title("📊 Personal Budget Tracker – Smart Spending Insights")
    st.markdown("Willkommen bei deinem persönlichen Finanz-Dashboard. Hier siehst du deine aktuelle finanzielle Situation auf einen Blick.")

    # KPIs abrufen
    kpis = get_kpi_stats()

    # Metrics Row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Ausgaben (aktueller Monat)", format_currency(kpis['this_month']),
                  delta=format_currency(kpis['this_month'] - kpis['prev_month']), delta_color="inverse")
    with col2:
        st.metric("Gesamtausgaben", format_currency(kpis['total_expenses']))
    with col3:
        st.metric("Anzahl Transaktionen", kpis['num_transactions'])
    with col4:
        st.metric("Top-Kategorie", kpis['top_category'], f"{kpis['top_category_amount']:.0f} CHF")

    st.markdown("---")

    # Layout mit 2 Spalten für Charts
    chart_col1, chart_col2 = st.columns(2)

    try:
        from database import get_all_expenses
        df = get_all_expenses()
        
        with chart_col1:
            st.subheader("Ausgaben nach Kategorie")
            if not df.empty:
                current_month_str = datetime.now().strftime("%Y-%m")
                df['month_str'] = pd.to_datetime(df['expense_date']).dt.strftime('%Y-%m')
                current_month_df = df[df['month_str'] == current_month_str]
                st.plotly_chart(plot_spending_by_category(current_month_df), use_container_width=True)
            else:
                st.info("Noch keine Daten vorhanden.")

        with chart_col2:
            st.subheader("Ausgabentrend")
            monthly_df = get_monthly_summary()
            if not monthly_df.empty:
                # Nur die letzten 6 Monate anzeigen
                monthly_df = monthly_df.head(6).sort_values(by=['year', 'month'])
                st.plotly_chart(plot_monthly_trend(monthly_df), use_container_width=True)
            else:
                st.info("Noch keine Daten vorhanden.")
                
    except Exception as e:
        st.error(f"Fehler beim Laden der Visualisierungen: {str(e)}")

    # Letzte Transaktionen
    st.markdown("---")
    st.subheader("Letzte 5 Transaktionen")
    if 'df' in locals() and not df.empty:
        recent = df.head(5)[['expense_date', 'category', 'description', 'amount_chf']]
        recent.columns = ['Datum', 'Kategorie', 'Beschreibung', 'Betrag (CHF)']
        st.dataframe(recent, use_container_width=True, hide_index=True)
    else:
        st.info("Noch keine Transaktionen erfasst.")

if __name__ == "__main__":
    main()
