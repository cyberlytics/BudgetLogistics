"""
Seite: Carrier-Pünktlichkeit

Zeigt die Performance-Analyse der Logistikpartner auf drei Ebenen:
    1. KPI-Überblick   
    2. Vergleich       
    3. Detailansicht   
"""

import streamlit as st
import plotly.express as px

from data.mock_data import (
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
    """Filtert einen DataFrame auf die ausgewählten Carrier."""
    return df[df["carrier"].isin(selected)]


def mean_delay(df) -> float:
    """Berechnet die durchschnittliche Verspätung über alle Zeilen."""
    return df["avg_delay_min"].mean()


def mean_on_time(df) -> float:
    """Berechnet die durchschnittliche Pünktlichkeitsquote."""
    return df["on_time_pct"].mean()


def total_trips(df) -> int:
    """Summiert die Gesamtanzahl der Fahrten."""
    return df["trips"].sum()


#Sidebar

def render_sidebar() -> list[str]:
    """Rendert die Filteroptionen in der Sidebar und gibt die Auswahl zurück."""
    with st.sidebar:
        st.header("Filter")

        selected = st.multiselect(
            label="Carrier auswählen",
            options=ALL_CARRIERS,
            default=ALL_CARRIERS[:5],
        )

        st.divider()

    return selected


#Ebene 1: KPI-Überblick

def render_kpi_section(df_filtered):
    """Zeigt drei Kennzahl-Kacheln für den gefilterten Datensatz."""
    st.subheader("Überblick")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        label="Ø Verspätung",
        value=f"{mean_delay(df_filtered):.0f} min",
    )
    col2.metric(
        label="Ø Pünktlichkeit",
        value=f"{mean_on_time(df_filtered):.0f} %",
    )
    col3.metric(
        label="Fahrten gesamt",
        value=f"{total_trips(df_filtered):,}",
    )


#Ebene 2: Carrier-Vergleich

def render_comparison_chart(df_filtered):
    """Zeigt ein Balkendiagramm aller ausgewählten Carrier nach Verspätung."""
    st.subheader("Carrier-Vergleich")

    df_sorted = df_filtered.sort_values("avg_delay_min", ascending=False)

    fig = px.bar(
        df_sorted,
        x="carrier",
        y="avg_delay_min",
        color="on_time_pct",
        color_continuous_scale="RdYlGn",
        labels={
            "avg_delay_min": "Ø Verspätung (min)",
            "carrier":       "Carrier",
            "on_time_pct":   "Pünktlichkeit %",
        },
        title="Verspätung pro Carrier (Mock-Daten)",
    )
    fig.update_layout(coloraxis_colorbar_title="Pünktlichkeit %")

    st.plotly_chart(fig, use_container_width=True)


#Ebene 3: Detailansicht

def render_detail_section(selected_carriers):
    """Zeigt Zeitreihe, Verteilung und Routen für einen einzelnen Carrier."""
    st.subheader("Detailansicht")

    chosen = st.selectbox(
        label="Carrier für Detailansicht wählen",
        options=selected_carriers,
    )

    render_timeseries(chosen)
    render_delay_distribution(chosen)
    render_route_breakdown(chosen)


def render_timeseries(carrier: str):
    """Zeigt die monatliche Verspätungsentwicklung für einen Carrier."""
    df = carrier_timeseries()
    df_carrier = df[df["carrier"] == carrier]

    fig = px.line(
        df_carrier,
        x="month",
        y="delay",
        markers=True,
        labels={"month": "Monat", "delay": "Ø Verspätung (min)"},
        title=f"Verspätung über Zeit – {carrier}",
    )

    st.plotly_chart(fig, use_container_width=True)


def render_delay_distribution(carrier: str):
    """Zeigt die Häufigkeitsverteilung der Verspätungen für einen Carrier."""
    df = carrier_delay_distribution()
    df_carrier = df[df["carrier"] == carrier]

    fig = px.histogram(
        df_carrier,
        x="delay",
        nbins=20,
        labels={"delay": "Verspätung (min)", "count": "Anzahl Fahrten"},
        title=f"Verspätungsverteilung – {carrier}",
    )

    st.plotly_chart(fig, use_container_width=True)


def render_route_breakdown(carrier: str):
    """Zeigt die durchschnittliche Verspätung pro Route für einen Carrier."""
    df = carrier_routes()
    df_carrier = df[df["carrier"] == carrier].sort_values("avg_delay", ascending=False)

    fig = px.bar(
        df_carrier,
        x="route",
        y="avg_delay",
        color="trips",
        labels={
            "route":     "Route",
            "avg_delay": "Ø Verspätung (min)",
            "trips":     "Anzahl Fahrten",
        },
        title=f"Verspätung nach Route – {carrier}",
    )

    st.plotly_chart(fig, use_container_width=True)


#Hauptfunktion

def main():
    """Einstiegspunkt der Carrier-Seite. Steuert den Aufbau der gesamten Seite."""
    st.title(f"{PAGE_TITLE}")

    selected_carriers = render_sidebar()

    if not selected_carriers:
        st.warning("Bitte mindestens einen Carrier auswählen.")
        return

    df_all     = carrier_summary()
    df_filtered = filter_by_carriers(df_all, selected_carriers)

    render_kpi_section(df_filtered)
    st.divider()
    render_comparison_chart(df_filtered)
    st.divider()
    render_detail_section(selected_carriers)

    st.divider()
    st.caption("BudgetLogistics · OTH Amberg-Weiden · 2026")


main()