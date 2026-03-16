"""
2_Category_Analysis.py – Analyse nach Kategorien
Personal Budget Tracker
"""

import streamlit as st
import pandas as pd
from datetime import date
from database import get_all_expenses, get_category_names
from charts import plot_spending_by_category, plot_category_bar_chart

st.set_page_config(page_title="Kategorie-Analyse", page_icon="🥧", layout="wide")

st.title("🥧 Kategorie-Analyse")
st.markdown("Verstehe im Detail, wofür du dein Geld ausgibst.")

# Filter
st.sidebar.header("Filter")
year_options = [date.today().year, date.today().year - 1]
selected_year = st.sidebar.selectbox("Jahr", year_options)
months = ["Gesamtes Jahr", "Januar", "Februar", "März", "April", "Mai", "Juni", 
          "Juli", "August", "September", "Oktober", "November", "Dezember"]
selected_month = st.sidebar.selectbox("Monat", months)

# Daten abrufen
df = get_all_expenses()

if df.empty:
    st.warning("Noch keine Daten vorhanden.")
    st.stop()

# Filtern
df['expense_date'] = pd.to_datetime(df['expense_date'])
filtered_df = df[df['expense_date'].dt.year == selected_year]

if selected_month != "Gesamtes Jahr":
    month_idx = months.index(selected_month)
    filtered_df = filtered_df[filtered_df['expense_date'].dt.month == month_idx]

if filtered_df.empty:
    st.info("Keine Daten für diesen Filter.")
else:
    total = filtered_df['amount_chf'].sum()
    st.metric(f"Gesamtausgaben im Zeitraum", f"{total:,.2f} CHF")
    
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(plot_spending_by_category(filtered_df), use_container_width=True)
    with col2:
        st.plotly_chart(plot_category_bar_chart(filtered_df), use_container_width=True)

    st.subheader("Detailübersicht")
    summary = filtered_df.groupby('category', as_index=False).agg(
        Total_CHF=('amount_chf', 'sum'),
        Anzahl_Buchungen=('id', 'count')
    ).sort_values('Total_CHF', ascending=False)
    
    summary['Anteil (%)'] = (summary['Total_CHF'] / total * 100).round(1)
    
    st.dataframe(
        summary,
        column_config={
            "Total_CHF": st.column_config.NumberColumn(format="%.2f CHF"),
            "Anteil (%)": st.column_config.ProgressColumn(format="%.1f%%", min_value=0, max_value=100)
        },
        hide_index=True,
        use_container_width=True
    )
