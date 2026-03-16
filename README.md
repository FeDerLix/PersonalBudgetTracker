# Personal Budget Tracker – Smart Spending Insights 💰

## Problemstellung
Viele Menschen erfassen zwar ihre Ausgaben gewissenhaft, haben aber dennoch Schwierigkeiten, ihre Ausgabegewohnheiten tiefgehend zu verstehen und zukünftiges Ausgabeverhalten vorherzusagen. Diese Applikation löst dieses Problem, indem sie eine smarte Budget-Tracking-Lösung mit Machine Learning verknüpft, um Ausgabentrends zu analysieren, Prognosen zu erstellen und finanzielle Anomalien (ungewöhnliche Ausgaben) automatisch zu erkennen.

Ziel des Projekts ist die Schaffung eines höheren finanziellen Bewusstseins und die Unterstützung bei Budgetentscheidungen.

## Projektarchitektur und Dateistruktur
Die App nutzt Streamlit als Frontend und SQLite als lokale Datenbank. Über benutzerdefinierte Module werden Hilfsfunktionen, ML-Prognosen und Plotly-Charts integriert.

```text
/
├── .streamlit/
│   └── config.toml           # Streamlit-Konfiguration und Theme
├── data/
│   └── budget_tracker.db     # SQLite Datenbank (wird generiert)
├── pages/
│   ├── 1_Expense_Tracker.py  # CRUD-Operationen für Ausgaben
│   ├── 2_Category_Analysis.py# Torten- und Balkendiagramme nach Kategorie
│   ├── 3_Monthly_Trends.py   # Trendanalyse
│   ├── 4_ML_Prediction.py    # KI-basierte Vorhersage und Anomalieerkennung
│   └── 5_Budget_Planner.py   # Budgets setzen und vergleichen
├── utils/
│   ├── helpers.py            # Formatierungsfunktionen
│   └── exchange_rates.py     # API-Integration für Währungen
├── app.py                    # Haupt-Dashboard
├── database.py               # Datenbankschicht (CRUD-Funktionen)
├── init_db.py                # Schemaerstellung und Mock-Daten (Seed)
├── ml_model.py               # RandomForest Modell & Z-Score Anomalien
├── charts.py                 # Sämtliche Plotly-Visualisierungen
├── requirements.txt          # Python-Abhängigkeiten
├── README.md                 # Diese Datei
└── CONTRIBUTIONS.md          # Beitrags-Matrix
```

## Datenbank (%Schema%)
Die Applikation verwendet SQLite ohne externe Server-Abhängigkeiten. Die Datenbank `budget_tracker.db` besteht aus folgenden Haupttabellen:
- **categories:** Vordefinierte Kategorien (Wohnen, Lebensmittel, etc.) plus Farbcodes.
- **expenses:** Alle Ausgaben inkl. Datum, Währung, Betrag, Betrag in CHF und Beschreibung.
- **monthly_summary:** Aggregierte historische Daten (hilfreich für schnelle Dashboard-Ladezeiten).
- **budgets:** Gesetzte Budgets pro Kategorie und Monat.
- **predictions:** Vom ML-Modell generierte historische Vorhersagen.

## Machine Learning
Das Projekt implementiert den `RandomForestRegressor` (`scikit-learn`), um die Gesamtausgaben des kommenden Monats vorherzusagen. 
- **Features:** Monat, Ausgaben Vormonat, Ausgaben Vor-Vormonat, Anzahl Transaktionen Vormonat.
- **Zielgrössen (Target):** Tatsächliche Ausgaben in CHF pro Monat.
Zusätzlich integriert die Datei `ml_model.py` eine **Analysefunktion zur Anomalie-Erkennung** via Z-Score. Transaktionen, die übermäßig hoch von der Standardabweichung innerhalb einer Kategorie abweichen, werden rot markiert.

## Installationsanleitung

Das Projekt setzt Python 3.9 oder höher voraus.

1. **Repository klonen oder herunterladen:**
   Wechsle im Terminal in den Projektordner.

2. **Abhängigkeiten installieren:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Datenbank initialisieren (erstellt auch Beispieldaten für 14 Monate):**
   ```bash
   python init_db.py
   ```

4. **Applikation starten:**
   ```bash
   streamlit run app.py
   ```
Die App öffnet sich automatisch unter `http://localhost:8501`.
