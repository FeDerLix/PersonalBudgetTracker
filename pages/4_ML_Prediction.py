"""
4_ML_Prediction.py – Machine Learning Prognosen und Anomalien
Personal Budget Tracker
"""

import streamlit as st
import pandas as pd
from ml_model import train_and_predict_next_month, detect_anomalies
from charts import plot_anomaly_scatter
from database import get_all_expenses, get_predictions
from utils.helpers import get_month_name

st.set_page_config(page_title="KI-Prognose (ML)", page_icon="🤖", layout="wide")

st.title("🤖 ML Prognose & Anomalieerkennung")
st.markdown("""
Nutze **Machine Learning**, um deine zukünftigen Ausgaben zu prognostizieren 
und ungewöhnliches Ausgabeverhalten (Anomalien) automatisch zu erkennen.
""")

tab1, tab2 = st.tabs(["🔮 Ausgaben-Prognose", "🚨 Anomalieerkennung"])

# --- TAB 1: ML Prognose ---
with tab1:
    st.subheader("Prognose für den nächsten Monat")
    st.write("Ein *RandomForestRegressor* analysiert deine historische Ausgabenhistorie, Trends und Transaktionsfrequenz, um die Kosten des nächsten Monats vorherzusagen.")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        if st.button("Prognose jetzt berechnen", type="primary"):
            with st.spinner("Trainiere Random Forest Modell..."):
                result = train_and_predict_next_month()
                
            if result.get("status") == "success":
                st.session_state['ml_result'] = result
                st.success("Modell erfolgreich trainiert!")
            else:
                st.error(result.get("message", "Ein Fehler ist aufgetreten."))
                
        # Anzeige der Ergebnisse, falls vorhanden
        if 'ml_result' in st.session_state:
            res = st.session_state['ml_result']
            m_name = get_month_name(res['target_month'])
            
            st.metric(
                label=f"Erwartete Ausgaben für {m_name} {res['target_year']}",
                value=f"{res['predicted_amount']:,.2f} CHF"
            )
            
            with st.expander("Modell-Metriken & Details"):
                st.write(f"**Modell:** RandomForestRegressor")
                st.write(f"**Mean Absolute Error (MAE):** ± {res['mae']:.2f} CHF")
                st.caption("Ein kleiner MAE-Wert bedeutet eine präzisere Vorhersage.")
                
    with col2:
        if 'ml_result' in st.session_state:
            st.write("**Welche Eigenschaften waren für die Vorhersage am wichtigsten?**")
            importance_df = st.session_state['ml_result']['feature_importance']
            st.bar_chart(importance_df.set_index('Feature'))
        else:
            # Zeige Historie
            st.write("**Bisherige Prognosen:**")
            hist_preds = get_predictions()
            if not hist_preds.empty:
                st.dataframe(hist_preds[['year', 'month', 'predicted_amount', 'mae']], hide_index=True)
            else:
                st.info("Klicke auf 'Berechnen', um die erste Prognose zu generieren.")

# --- TAB 2: Anomalieerkennung ---
with tab2:
    st.subheader("Statistische Anomalie-Erkennung")
    st.markdown("""
    Findet unerwartet hohe Ausgaben basierend auf der historischen Standardabweichung 
    innerhalb der jeweiligen Kategorie (Z-Score > Threshold).
    """)
    
    threshold = st.slider("Empfindlichkeit (Z-Score Schwellenwert)", min_value=1.5, max_value=4.0, value=2.5, step=0.1, 
                         help="Niedriger bedeutet empfindlicher (mehr Anomalien). Normal ist 2.0 bis 3.0.")
    
    if st.button("Auf Anomalien prüfen"):
        with st.spinner("Analysiere Transaktionen..."):
            df = get_all_expenses()
            anomalies = detect_anomalies(threshold_z=threshold)
            
        if anomalies.empty:
            st.success("Keine ungewöhnlichen Ausgaben gefunden. Alles sieht normal aus!")
            if not df.empty:
                st.plotly_chart(plot_anomaly_scatter(df, pd.DataFrame()), use_container_width=True)
        else:
            st.warning(f"Achtung: {len(anomalies)} mögliche Anomalien entdeckt!")
            
            # Anzeige im Chart
            st.plotly_chart(plot_anomaly_scatter(df, anomalies), use_container_width=True)
            
            # Anzeige als Tabelle
            st.subheader("Details der Anomalien")
            disp = anomalies[['expense_date', 'category', 'amount_chf', 'description', 'z_score']].copy()
            disp['z_score'] = disp['z_score'].round(2)
            
            st.dataframe(
                disp.style.highlight_max(subset=['z_score'], color='#ff6b6b'),
                use_container_width=True,
                hide_index=True
            )
