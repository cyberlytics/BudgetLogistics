"""
Seite: Länder-Pünktlichkeit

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
    get_real_country_summary,
    get_real_country_timeseries,
    get_real_country_delay_distribution,
    get_real_country_routes,
)

st.set_page_config(page_title="Länder-Pünktlichkeit – BudgetLogistics", layout="wide")
apply_global_css()


def fetch_country_summary() -> pd.DataFrame:
    """Gibt eine aggregierte Übersicht der country-Performance zurück."""
    return get_real_country_summary()


def fetch_country_timeseries() -> pd.DataFrame:
    """Gibt monatliche Verspätungswerte pro Land zurück."""
    return get_real_country_timeseries()


def fetch_country_delay_distribution() -> pd.DataFrame:
    """Gibt die Verspätungsverteilung pro Land auf Fahrtebene zurück."""
    return get_real_country_delay_distribution()


def fetch_country_routes() -> pd.DataFrame:
    """Gibt die durchschnittliche Verspätung pro Route und Land zurück."""
    return get_real_country_routes()


def render_sidebar(all_country: list) -> list:
    """Rendert den Länder-Filter in der Sidebar und gibt die Auswahl zurück."""
    with st.sidebar:
        st.markdown("<h2>Filter</h2>", unsafe_allow_html=True)

        selected = st.multiselect(
            label="Herkunftsländer",
            options=all_country,
            default=all_country[:5],
        )

    return selected


def render_kpis(df):
    """Zeigt drei Kennzahl-Kacheln für den gefilterten Country-Datensatz."""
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
    """Zeigt ein Balkendiagramm aller ausgewählten Länder sortiert nach Verspätung."""
    df_sorted = df.sort_values("avg_delay_min", ascending=False)

    fig = px.bar(
        df_sorted,
        x="country",
        y="avg_delay_min",
        color="on_time_pct",
        color_continuous_scale="RdYlGn",
        labels={
            "avg_delay_min": "Durchschn. Verspätung (min)",
            "country":       "Land",
            "on_time_pct":   "Pünktlichkeit %",
        },
    )
    fig.update_layout(coloraxis_colorbar_title="Pünktlichkeit %")
    fig = plotly_layout(fig, "Verspätung pro Land")

    st.plotly_chart(fig, use_container_width=True)

def render_distribution(country: str):
    """Zeigt die Häufigkeitsverteilung der Verspätungen für ein Land."""
    df = fetch_country_delay_distribution()
    df = df[df["country"] == country]

    fig = px.histogram(
        df,
        x="delay",
        nbins=20,
        labels={"delay": "Verspätung (min)", "count": "Anzahl Fahrten"},
        color_discrete_sequence=[ACCENT],
    )
    fig = plotly_layout(fig, f"Verspätungsverteilung – {country}")

    st.plotly_chart(fig, use_container_width=True)


def render_routes(country: str):
    """Zeigt die durchschnittliche Verspätung pro Route für ein Land."""
    df = fetch_country_routes()
    df = df[df["country"] == country].sort_values("avg_delay", ascending=False)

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
    fig = plotly_layout(fig, f"Verspätung nach Route – {country}")

    st.plotly_chart(fig, use_container_width=True)


def render_detail(selected_country: list):
    """Rendert Verteilung und Routen für einen ausgewähltes Land."""
    # Umlaut-Schreibweise korrigiert für fehlerfreie Ausführung
    chosen = st.selectbox("Land für Detailansicht", options=selected_country)

    tab1, tab2 = st.tabs(["Verteilung", "Routen"])

    with tab1:
        render_distribution(chosen)
    with tab2:
        render_routes(chosen)


def main():
    """Steuert den vollständigen Aufbau der Länder-Seite."""
    st.markdown("<h1>Länder-Pünktlichkeit</h1>", unsafe_allow_html=True)
    st.markdown(
        '<p style="color:#94A3B8;font-size:0.875rem;margin-top:0;">Zuverlässigkeit nach Herkunftsland der Schiffe auf Basis von AIS-Daten</p>',
        unsafe_allow_html=True,
    )

    df_all       = fetch_country_summary()
    all_country = df_all["country"].tolist()
    selected     = render_sidebar(all_country)

    if not selected:
        st.warning("Bitte mindestens ein Land auswählen.")
        return

    df_filtered = df_all[df_all["country"].isin(selected)]

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<h2>Überblick</h2>", unsafe_allow_html=True)
    render_kpis(df_filtered)

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<h2>Länder-Vergleich</h2>", unsafe_allow_html=True)
    render_comparison(df_filtered)

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<h2>Detailansicht</h2>", unsafe_allow_html=True)
    render_detail(selected)

    page_footer()

main()