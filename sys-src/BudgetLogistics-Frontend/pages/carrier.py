"""
Seite: Carrier-Pünktlichkeit

Analysiert die Performance der Logistikpartner auf drei Ebenen:
    1. KPI-Überblick  
    2. Vergleich       
    3. Detailansicht   
"""

import sys
import os

import pandas as pd
import streamlit as st
import plotly.express as px

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from style import apply_global_css, kpi_card, page_footer, plotly_layout, ACCENT
from data.athena import (
    get_real_carrier_summary,
    get_real_carrier_timeseries,
    get_real_carrier_delay_distribution,
    get_real_carrier_routes,
)

st.set_page_config(page_title="Carrier-Pünktlichkeit – BudgetLogistics", layout="wide")
apply_global_css()


def fetch_carrier_summary() -> pd.DataFrame:
    """Gibt eine aggregierte Übersicht der Carrier-Performance zurück."""
    return get_real_carrier_summary()


def fetch_carrier_timeseries() -> pd.DataFrame:
    """Gibt monatliche Verspätungswerte pro Carrier zurück."""
    return get_real_carrier_timeseries()


def fetch_carrier_delay_distribution() -> pd.DataFrame:
    """Gibt die Verspätungsverteilung pro Carrier auf Fahrtebene zurück."""
    return get_real_carrier_delay_distribution()


def fetch_carrier_routes() -> pd.DataFrame:
    """Gibt die durchschnittliche Verspätung pro Route und Carrier zurück."""
    return get_real_carrier_routes()


def render_sidebar(all_carriers: list) -> list:
    """Rendert den Carrier-Filter in der Sidebar und gibt die Auswahl zurück."""
    with st.sidebar:
        st.markdown("<h2>Filter</h2>", unsafe_allow_html=True)

        selected = st.multiselect(
            label="Carrier",
            options=all_carriers,
            default=all_carriers[:5],
        )

    return selected


def render_kpis(df):
    """Zeigt drei Kennzahl-Kacheln für den gefilterten Carrier-Datensatz."""
    avg_delay  = df["avg_delay_min"].mean()
    avg_ontime = df["on_time_pct"].mean()
    trips      = df["trips"].sum()

    delay_tone  = "good" if avg_delay < 15 else ("warn" if avg_delay < 35 else "bad")
    ontime_tone = "good" if avg_ontime > 90 else ("warn" if avg_ontime > 75 else "bad")

    col1, col2, col3 = st.columns(3)
    with col1:
        kpi_card("Durchschn. Verspätung", f"{avg_delay:.0f} min", delay_tone)
    with col2:
        kpi_card("Pünktlichkeitsquote", f"{avg_ontime:.0f} %", ontime_tone)
    with col3:
        kpi_card("Fahrten gesamt", f"{trips:,}")


def render_comparison(df):
    """Zeigt ein Balkendiagramm aller ausgewählten Carrier sortiert nach Verspätung."""
    df_sorted = df.sort_values("avg_delay_min", ascending=False)

    fig = px.bar(
        df_sorted,
        x="carrier",
        y="avg_delay_min",
        color="on_time_pct",
        color_continuous_scale="RdYlGn",
        labels={
            "avg_delay_min": "Durchschn. Verspätung (min)",
            "carrier":       "Carrier",
            "on_time_pct":   "Pünktlichkeit %",
        },
    )
    fig.update_layout(coloraxis_colorbar_title="Pünktlichkeit %")
    fig = plotly_layout(fig, "Verspätung pro Carrier")

    st.plotly_chart(fig, use_container_width=True)

def render_distribution(carrier: str):
    """Zeigt die Häufigkeitsverteilung der Verspätungen für einen Carrier."""
    df = fetch_carrier_delay_distribution()
    df = df[df["carrier"] == carrier]

    fig = px.histogram(
        df,
        x="delay",
        nbins=20,
        labels={"delay": "Verspätung (min)", "count": "Anzahl Fahrten"},
        color_discrete_sequence=[ACCENT],
    )
    fig = plotly_layout(fig, f"Verspätungsverteilung – {carrier}")

    st.plotly_chart(fig, use_container_width=True)


def render_routes(carrier: str):
    """Zeigt die durchschnittliche Verspätung pro Route für einen Carrier."""
    df = fetch_carrier_routes()
    df = df[df["carrier"] == carrier].sort_values("avg_delay", ascending=False)

    fig = px.bar(
        df,
        x="route",
        y="avg_delay",
        color="trips",
        color_continuous_scale="Blues",
        labels={
            "route":     "Route",
            "avg_delay": "Durchschn. Verspätung (min)",
            "trips":     "Fahrten",
        },
    )
    fig = plotly_layout(fig, f"Verspätung nach Route – {carrier}")

    st.plotly_chart(fig, use_container_width=True)


def render_detail(selected_carriers: list):
    """Rendert Verteilung und Routen für einen ausgewählten Carrier."""
    # Umlaut-Schreibweise korrigiert für fehlerfreie Ausführung
    chosen = st.selectbox("Carrier für Detailansicht", options=selected_carriers)

    tab1, tab2 = st.tabs(["Verteilung", "Routen"])

    with tab1:
        render_distribution(chosen)
    with tab2:
        render_routes(chosen)


def main():
    """Steuert den vollständigen Aufbau der Carrier-Seite."""
    st.markdown("<h1>Carrier-Pünktlichkeit</h1>", unsafe_allow_html=True)
    st.markdown(
        '<p style="color:#94A3B8;font-size:0.875rem;margin-top:0;">Zuverlässigkeit der Logistikpartner auf Basis von AIS-Daten</p>',
        unsafe_allow_html=True,
    )

    df_all       = fetch_carrier_summary()
    all_carriers = df_all["carrier"].tolist()
    selected     = render_sidebar(all_carriers)

    if not selected:
        st.warning("Bitte mindestens einen Carrier auswählen.")
        return

    df_filtered = df_all[df_all["carrier"].isin(selected)]

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<h2>Überblick</h2>", unsafe_allow_html=True)
    render_kpis(df_filtered)

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<h2>Carrier-Vergleich</h2>", unsafe_allow_html=True)
    render_comparison(df_filtered)

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<h2>Detailansicht</h2>", unsafe_allow_html=True)
    render_detail(selected)

    page_footer()

if __name__ == "__main__":
    main()