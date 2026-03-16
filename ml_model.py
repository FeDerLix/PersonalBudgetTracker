"""
ml_model.py – Machine Learning Modelle für Vorhersagen und Anomalieerkennung
Personal Budget Tracker
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from datetime import datetime
import warnings
from database import get_all_expenses, save_prediction, get_category_names

warnings.filterwarnings('ignore')

def prepare_monthly_data() -> pd.DataFrame:
    """Bereitet die historischen Ausgabendaten pro Monat vor."""
    df = get_all_expenses()
    if df.empty:
        return pd.DataFrame()
        
    df['expense_date'] = pd.to_datetime(df['expense_date'])
    df['year'] = df['expense_date'].dt.year
    df['month'] = df['expense_date'].dt.month
    
    # Aggregation nach Jahr und Monat
    monthly_df = df.groupby(['year', 'month']).agg(
        total_amount=('amount_chf', 'sum'),
        num_transactions=('id', 'count')
    ).reset_index()
    
    monthly_df = monthly_df.sort_values(['year', 'month']).reset_index(drop=True)
    
    # Features für Zeitreihen-Vorhersage erstellen (Lag-Features)
    monthly_df['prev_month_amount'] = monthly_df['total_amount'].shift(1)
    monthly_df['prev_2month_amount'] = monthly_df['total_amount'].shift(2)
    monthly_df['prev_month_tx'] = monthly_df['num_transactions'].shift(1)
    
    # NaN-Werte füllen (für die ersten Monate)
    monthly_df.bfill(inplace=True)
    
    return monthly_df

def train_and_predict_next_month() -> dict:
    """
    Trainiert einen RandomForestRegressor auf historischen Daten 
    und prognostiziert die Ausgaben für den nächsten Monat.
    """
    df = prepare_monthly_data()
    
    if df.empty or len(df) < 3:
        return {"status": "error", "message": "Nicht genügend Daten für eine Vorhersage vorhanden (mindestens 3 Monate benötigt)."}
        
    # Features (X) und Target (y)
    features = ['month', 'prev_month_amount', 'prev_2month_amount', 'prev_month_tx']
    X = df[features]
    y = df['total_amount']
    
    # Modell initialisieren und trainieren
    model = RandomForestRegressor(n_estimators=100, random_state=42, max_depth=5)
    model.fit(X, y)
    
    # Auswertung auf Trainingsdaten
    predictions = model.predict(X)
    mae = mean_absolute_error(y, predictions)
    
    # Vorhersage für nächsten Monat
    last_row = df.iloc[-1]
    
    next_month = int(last_row['month']) + 1
    next_year = int(last_row['year'])
    if next_month > 12:
        next_month = 1
        next_year += 1
        
    X_next = pd.DataFrame([{
        'month': next_month,
        'prev_month_amount': last_row['total_amount'],
        'prev_2month_amount': last_row['prev_month_amount'],
        'prev_month_tx': last_row['num_transactions']
    }])
    
    pred_amount = float(model.predict(X_next)[0])
    
    # In DB speichern
    save_prediction(next_year, next_month, pred_amount, "RandomForestRegressor", mae)
    
    # Feature Importance
    importance = pd.DataFrame({
        'Feature': ['Monat', 'Ausgaben Vormonat', 'Ausgaben Vor-vormonat', 'Anzahl Trans. Vormonat'],
        'Wichtigkeit': model.feature_importances_
    }).sort_values('Wichtigkeit', ascending=False)
    
    return {
        "status": "success",
        "predicted_amount": pred_amount,
        "target_year": next_year,
        "target_month": next_month,
        "mae": mae,
        "feature_importance": importance,
        "historical_data": df
    }

def detect_anomalies(threshold_z: float = 2.0) -> pd.DataFrame:
    """
    Findet ungewöhnlich hohe Ausgaben basierend auf Z-Score pro Kategorie.
    Z-Score = (Wert - Mittelwert) / Standardabweichung
    """
    df = get_all_expenses()
    if df.empty:
        return pd.DataFrame()
        
    anomalies_list = []
    
    # Gruppieren nach Kategorie, um kat-spezifische Ausreisser zu finden
    categories = df['category'].unique()
    
    for cat in categories:
        cat_df = df[df['category'] == cat].copy()
        
        # Brauchen mindestens 3 Einträge in der Kategorie für sinnvolle Statistik
        if len(cat_df) < 3:
            continue
            
        mean = cat_df['amount_chf'].mean()
        std = cat_df['amount_chf'].std()
        
        # Wenn Standardabweichung sehr klein ist (z.B. fixe Miete), ignorieren
        if std < 1.0:
            continue
            
        # Z-Score berechnen
        cat_df['z_score'] = (cat_df['amount_chf'] - mean) / std
        
        # Ausreisser filtern
        outliers = cat_df[cat_df['z_score'] > threshold_z]
        if not outliers.empty:
            anomalies_list.append(outliers)
            
    if anomalies_list:
        anomalies_df = pd.concat(anomalies_list)
        return anomalies_df.sort_values('expense_date', ascending=False)
        
    return pd.DataFrame()
