"""
charts.py – Plotly Visualisierungen
Personal Budget Tracker
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime

# Konsistente Farben für Kategorien aus DB (Mock)
def get_category_color_map():
    # In der Realität würden wir dies aus der DB laden
    return {
        "Wohnen": "#FF6B6B",
        "Lebensmittel": "#4ECDC4",
        "Transport": "#45B7D1",
        "Freizeit": "#96CEB4",
        "Gesundheit": "#FFEAA7",
        "Kleidung": "#DDA0DD",
        "Bildung": "#98D8C8",
        "Elektronik": "#F7DC6F",
        "Restaurant": "#E8A87C",
        "Reisen": "#85C1E9",
        "Sport": "#82E0AA",
        "Sonstiges": "#AEB6BF"
    }

color_discrete_map = get_category_color_map()
TEMPLATE = "plotly_dark"

def plot_spending_by_category(df: pd.DataFrame) -> go.Figure:
    """Pie-Chart der Ausgaben pro Kategorie."""
    if df.empty:
        return px.pie(title="Keine Daten vorhanden", template=TEMPLATE)
        
    summary = df.groupby('category', as_index=False)['amount_chf'].sum()
    
    fig = px.pie(
        summary, 
        values='amount_chf', 
        names='category',
        title="Ausgaben nach Kategorie",
        color='category',
        color_discrete_map=color_discrete_map,
        hole=0.4,
        template=TEMPLATE
    )
    fig.update_traces(textposition='inside', textinfo='percent+label')
    fig.update_layout(margin=dict(t=50, b=20, l=20, r=20))
    return fig

def plot_monthly_trend(monthly_df: pd.DataFrame) -> go.Figure:
    """Liniendiagramm für monatliche Ausgaben."""
    if monthly_df.empty:
        return px.line(title="Keine Daten vorhanden", template=TEMPLATE)
        
    # Monat/Jahr für x-Achse formatieren
    monthly_df['period'] = monthly_df.apply(lambda r: f"{int(r['year'])}-{int(r['month']):02d}", axis=1)
    
    fig = px.line(
        monthly_df,
        x='period',
        y='total_amount',
        title="Ausgabenverlauf über Zeit",
        markers=True,
        template=TEMPLATE,
        labels={'period': 'Monat', 'total_amount': 'Ausgaben (CHF)'}
    )
    fig.update_traces(line_color="#6C63FF", line_width=3, marker=dict(size=8))
    fig.update_layout(xaxis_tickangle=-45)
    return fig

def plot_category_bar_chart(df: pd.DataFrame) -> go.Figure:
    """Bar-Chart für Ausgaben pro Kategorie, absteigend."""
    if df.empty:
        return px.bar(title="Keine Daten vorhanden", template=TEMPLATE)
        
    summary = df.groupby('category', as_index=False)['amount_chf'].sum().sort_values('amount_chf', ascending=True)
    
    fig = px.bar(
        summary,
        x='amount_chf',
        y='category',
        orientation='h',
        title="Ausgaben pro Kategorie (CHF)",
        color='category',
        color_discrete_map=color_discrete_map,
        template=TEMPLATE,
        labels={'amount_chf': 'Betrag (CHF)', 'category': ''}
    )
    fig.update_layout(showlegend=False)
    return fig

def plot_budget_vs_actual(df: pd.DataFrame) -> go.Figure:
    """Vergleich Budget vs Tatsächliche Ausgaben als Grouped Bar Chart."""
    if df.empty:
        return px.bar(title="Keine Budgetdaten vorhanden", template=TEMPLATE)
        
    # Daten ins Long-Format bringen für Plotly
    long_df = pd.melt(
        df, 
        id_vars=['category'], 
        value_vars=['budget', 'actual'],
        var_name='Type', 
        value_name='Amount'
    )
    
    long_df['Type'] = long_df['Type'].replace({'budget': 'Budget', 'actual': 'Tatsächlich (CHF)'})
    
    fig = px.bar(
        long_df,
        x='category',
        y='Amount',
        color='Type',
        barmode='group',
        title="Budget vs. Tatsächliche Ausgaben",
        template=TEMPLATE,
        color_discrete_map={'Budget': '#A0A0A0', 'Tatsächlich (CHF)': '#6C63FF'},
        labels={'category': 'Kategorie', 'Amount': 'Betrag (CHF)', 'Type': ''}
    )
    fig.update_layout(xaxis_tickangle=-45)
    return fig

def plot_anomaly_scatter(df: pd.DataFrame, anomalies: pd.DataFrame) -> go.Figure:
    """Scatter-Plot, der alle Ausgaben zeigt und Ausreisser hervorhebt."""
    if df.empty:
        return px.scatter(title="Keine Daten vorhanden", template=TEMPLATE)
        
    fig = go.Figure()
    
    # Normale Ausgaben (Hintergrundrauschen, grau)
    normal_df = df[~df['id'].isin(anomalies['id']) if not anomalies.empty else [True]*len(df)]
    fig.add_trace(go.Scatter(
        x=normal_df['expense_date'],
        y=normal_df['amount_chf'],
        mode='markers',
        name='Normale Ausgaben',
        marker=dict(color='rgba(150, 150, 150, 0.5)', size=6),
        text=normal_df['description'],
        hovertemplate="<b>%{x}</b><br>Betrag: %{y:.2f} CHF<br>Beschreibung: %{text}<extra></extra>"
    ))
    
    # Anomalien (Rot, hervorgehoben)
    if not anomalies.empty:
        fig.add_trace(go.Scatter(
            x=anomalies['expense_date'],
            y=anomalies['amount_chf'],
            mode='markers',
            name='Anomalien',
            marker=dict(color='#FF6B6B', size=12, symbol='star'),
            text=anomalies['description'] + " (" + anomalies['category'] + ")",
            hovertemplate="<b>ACHTUNG ANOMALIE!</b><br>Datum: %{x}<br>Betrag: %{y:.2f} CHF<br>Beschreibung: %{text}<extra></extra>"
        ))
        
    fig.update_layout(
        title="Ausgaben über Zeit mit Anomalieerkennung",
        template=TEMPLATE,
        xaxis_title="Datum",
        yaxis_title="Betrag (CHF)",
        hovermode="closest"
    )
    
    return fig
