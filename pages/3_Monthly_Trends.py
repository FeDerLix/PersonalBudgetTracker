"""
3_Monthly_Trends.py – Analyse über die Zeit
Personal Budget Tracker
"""

import streamlit as st
import pandas as pd
from database import get_monthly_summary, get_all_expenses
from charts import plot_monthly_trend

st.set_page_config(page_title="Monatliche Trends", page_icon="📈", layout="wide")

st.title("📈 Monatliche Trends")
st.markdown("Beobachte, wie sich deine Ausgaben über die Monate entwickeln.")

monthly_df = get_monthly_summary()

if monthly_df.empty:
    st.warning("Es sind noch keine Daten für eine Trendanalyse vorhanden.")
    st.stop()
    
# Neuste Daten zuerst für die Tabelle, aber historisch soriert für den Chart
monthly_df_sorted = monthly_df.sort_values(['year', 'month'])

st.plotly_chart(plot_monthly_trend(monthly_df_sorted), use_container_width=True)

st.subheader("Monatsübersicht (Tabelle)")
# Formatierung für die Anzeige
display_df = monthly_df.copy()
display_df['Monat'] = display_df.apply(lambda r: f"{int(r['month']):02d}/{int(r['year'])}", axis=1)

cols = ['Monat', 'total_amount', 'num_transactions', 'avg_amount']
display_tbl = display_df[cols].copy()
display_tbl.columns = ['Monat', 'Total (CHF)', 'Anzahl Transaktionen', 'Ø pro Transaktion (CHF)']

st.dataframe(
    display_tbl,
    column_config={
        "Total (CHF)": st.column_config.NumberColumn(format="%.2f"),
        "Ø pro Transaktion (CHF)": st.column_config.NumberColumn(format="%.2f")
    },
    hide_index=True,
    use_container_width=True
)

st.markdown("---")
st.subheader("Vergleich: Dieser Monat vs. Letzter Monat")

# Finde aktuellen und letzten verfügbaren Monat
if len(monthly_df) >= 2:
    months_desc = monthly_df.sort_values(['year', 'month'], ascending=[False, False])
    current = months_desc.iloc[0]
    previous = months_desc.iloc[1]
    
    diff = current['total_amount'] - previous['total_amount']
    diff_pct = (diff / previous['total_amount']) * 100 if previous['total_amount'] > 0 else 0
    
    st.metric(
        label=f"Differenz {int(current['month']):02d}/{int(current['year'])} zu {int(previous['month']):02d}/{int(previous['year'])}",
        value=f"{current['total_amount']:,.2f} CHF",
        delta=f"{diff:,.2f} CHF ({diff_pct:.1f}%)",
        delta_color="inverse" # Weniger ist besser
    )
    
    if diff > 0:
        st.info("💡 **Tipp:** Deine Ausgaben sind diesen Monat gestiegen. Schaue in der Kategorie-Analyse nach, welche Bereiche dafür verantwortlich waren.")
    else:
        st.success("🎉 **Super!** Du hast im Vergleich zum Vormonat Geld gespart.")
