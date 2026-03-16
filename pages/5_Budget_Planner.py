"""
5_Budget_Planner.py – Budgets setzen und überwachen
Personal Budget Tracker
"""

import streamlit as st
import pandas as pd
from datetime import date
from database import get_category_names, set_budget, get_budget_vs_actual
from charts import plot_budget_vs_actual

st.set_page_config(page_title="Budget Planer", page_icon="🎯", layout="wide")

st.title("🎯 Budget Planer")
st.markdown("Setze dir monatliche Ziele pro Kategorie und verfolge deine Fortschritte.")

# Toolbar
col1, col2 = st.columns(2)
with col1:
    today = date.today()
    selected_year = st.selectbox("Jahr auswählen", [today.year, today.year - 1, today.year + 1], index=0)
with col2:
    months = ["Januar", "Februar", "März", "April", "Mai", "Juni", 
              "Juli", "August", "September", "Oktober", "November", "Dezember"]
    selected_month = st.selectbox("Monat auswählen", range(1, 13), index=today.month-1, format_func=lambda x: months[x-1])

st.markdown("---")

# Main Content
left_col, right_col = st.columns([1, 2])

with left_col:
    st.subheader("Budget Setzen")
    categories = get_category_names()
    
    with st.form("budget_form"):
        cat = st.selectbox("Kategorie", categories)
        budget_amt = st.number_input("Monatliches Budget (CHF)", min_value=0.0, step=10.0, format="%.2f")
        submit = st.form_submit_button("Speichern")
        
        if submit:
            set_budget(cat, budget_amt, selected_year, selected_month)
            st.success(f"Budget für {cat} ({selected_month}/{selected_year}) auf {budget_amt} CHF gesetzt.")
            
with right_col:
    st.subheader(f"Budget vs. Ist – {months[selected_month-1]} {selected_year}")
    
    comparison_df = get_budget_vs_actual(selected_year, selected_month)
    
    if comparison_df.empty:
        st.info("Noch keine Budgets für diesen Monat definiert.")
    else:
        # Fehlende Budgets als 0 behandeln in Charts
        st.plotly_chart(plot_budget_vs_actual(comparison_df), use_container_width=True)
        
        st.write("Detailansicht:")
        comparison_df['Differenz'] = comparison_df['budget'] - comparison_df['actual']
        comparison_df['Status'] = comparison_df['Differenz'].apply(lambda x: "🔴 Über Budget" if x < 0 else "🟢 Im Budget")
        
        # Sort by actual
        comparison_df = comparison_df.sort_values('actual', ascending=False)
        
        st.dataframe(
            comparison_df[['category', 'budget', 'actual', 'Differenz', 'Status']],
            column_config={
                "budget": st.column_config.NumberColumn("Budget (CHF)", format="%.2f"),
                "actual": st.column_config.NumberColumn("Tatsächlich (CHF)", format="%.2f"),
                "Differenz": st.column_config.NumberColumn("Verbleibend (CHF)", format="%.2f")
            },
            hide_index=True,
            use_container_width=True
        )
