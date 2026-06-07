"""
Seite: Zeigt die Pünktlichkeit der Carrier

Zeigt Analyse der Logistikpartner auf drei Ebenen:
    1. Kennzahlen auf einen Blick
    2. Balkendiagramm aller ausgewählten Carrier
    3. Zeitreihe, Verteilung und Routen eines Carriers
"""

import streamlit as st
import plotly.express as px

from data.mock_data import (
    carrier_id,
    carrier_summary,
    carrier_timeseries,
    carrier_delay_distribution,
    carrier_routes,
)

#Konstanten

PAGE_TITLE = "Carrier-Pünktlichkeit"
ALL_CARRIERS = carrier_summary()["carrier"].tolist()


#Hilfsfunktionen
def filter_by_carriers(df, selected):
    """Filtert einen Dataframe auf die ausgewählten Carrier"""
    return df[df("carrier").isin(selected)]

def mean_delay(df) -> float:
    """Berechnet die durchschnittliche Verpätung aus allen Zeilen"""
    return df["average delay per min"].mean()
