"""
Seite: Carrier-Pünktlichkeit

Analysiert die Performance der Logistikpartner auf vier Ebenen:
    1. KPI-Überblick  
    2. Vergleich & Trends      
    3. Detailansicht   
    4. Datenexport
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

#Data Fetch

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


#Side BAr

def render_sidebar(all_carriers: list, available_months: list = None) -> tuple:
    """Rendert die Filter-Steuerung in der Sidebar."""
    with st.sidebar:
        st.markdown("<h2>Filter & Export</h2>", unsafe_allow_html=True)

        # 1. Carrier Filter
        selected_carriers = st.multiselect(
            label="Carrier auswählen",
            options=all_carriers,
            default=all_carriers[:5],
        )

        # 2. Zeitlicher Filter (falls Monate in den Zeitreihendaten vorhanden sind)
        selected_months = None
        if available_months:
            st.markdown("---")
            selected_months = st.multiselect(
                label="Analysezeitraum (Monate)",
                options=sorted(available_months),
                default=sorted(available_months),
                help="Filtert die Trend-Analysen auf bestimmte Monate."
            )

    return selected_carriers, selected_months


#Rendering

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
    """Zeigt ein Balkendiagramm mit einer SLA-Referenzlinie."""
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
    
    # SLA- Limit: Wie lange darf sich ein Schiff verspäten, bis er den Vertrag bricht?

    sla_limit = 30
    fig.add_hline(
        y=sla_limit, 
        line_dash="dash", 
        line_color="#EF4444", 
        annotation_text=f"SLA-Limit ({sla_limit} min)", 
        annotation_position="top left"
    )
    
    fig = plotly_layout(fig, "Verspätung pro Carrier vs. SLA-Limit")
    st.plotly_chart(fig, use_container_width=True)


def render_trend(selected_carriers: list, selected_months: list):
    """Nutzt fetch_carrier_timeseries(), um die historische Entwicklung anzuzeigen."""
    df_ts = fetch_carrier_timeseries()
    
    # Filter auf ausgewählte Carrier & Monate anwenden
    df_filtered = df_ts[df_ts["carrier"].isin(selected_carriers)]
    if selected_months:
        df_filtered = df_filtered[df_filtered["month"].isin(selected_months)]

    if df_filtered.empty:
        st.info("Keine historischen Trenddaten für die Auswahl vorhanden.")
        return

    # Sortieren nach der numerischen Monatsspalte
    if "month_n" in df_filtered.columns:
        df_filtered = df_filtered.sort_values("month_n")
    else:
        df_filtered = df_filtered.sort_values("month")

    fig = px.line(
        df_filtered,
        x="month",
        y="delay",
        color="carrier",
        markers=True,
        labels={
            "month": "Monat",
            "delay": "Durchschn. Verspätung (min)",
            "carrier": "Logistikpartner"
        }
    )
    fig = plotly_layout(fig, "Verspätungstrend im Zeitverlauf")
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
    
    fig.update_traces(width=0.2)
    
    fig = plotly_layout(fig, f"Verspätung nach Route – {carrier}")
    st.plotly_chart(fig, use_container_width=True)

def render_detail(selected_carriers: list):
    """Rendert Verteilung und Routen für einen ausgewählten Carrier."""
    chosen = st.selectbox("Carrier für Detailansicht", options=selected_carriers)

    tab1, tab2 = st.tabs(["Verteilung", "Routen"])
    with tab1:
        render_distribution(chosen)
    with tab2:
        render_routes(chosen)


def render_export_section(df_filtered: pd.DataFrame):
    """Ermöglicht den schnellen CSV-Download der gefilterten Übersicht."""
    st.markdown("---")
    st.markdown("### 📥 Daten-Export")
    
    # CSV-Konvertierung vorbereiten
    csv = df_filtered.to_csv(index=False).encode('utf-8')
    
    st.download_button(
        label="Aktuelle Übersicht als CSV herunterladen",
        data=csv,
        file_name="carrier_performance_export.csv",
        mime="text/csv",
    )

#Main

def main():
    """Steuert den vollständigen Aufbau der Carrier-Seite."""
    st.markdown("<h1>Carrier-Pünktlichkeit</h1>", unsafe_allow_html=True)
    st.markdown(
        '<p style="color:#94A3B8;font-size:0.875rem;margin-top:0;">Zuverlässigkeit der Logistikpartner auf Basis von AIS-Daten</p>',
        unsafe_allow_html=True,
    )

    # Basisdaten laden
    df_all = fetch_carrier_summary()
    all_carriers = df_all["carrier"].tolist()
    
    # Vorbereitung Monate für den Sidebar-Filter
    df_ts_init = fetch_carrier_timeseries()
    available_months = df_ts_init["month"].unique().tolist() if "month" in df_ts_init.columns else None

    # Sidebar Filter rendern
    selected, selected_months = render_sidebar(all_carriers, available_months)

    if not selected:
        st.warning("Bitte mindestens einen Carrier auswählen.")
        return

    # Daten filtern
    df_filtered = df_all[df_all["carrier"].isin(selected)]

    # KPI-Sektion
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<h2>Überblick</h2>", unsafe_allow_html=True)
    render_kpis(df_filtered)

    # Vergleich & Trends (Zwei Spalten für optimale Platznutzung)
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<h2>Carrier-Vergleich & Trends</h2>", unsafe_allow_html=True)
    
    col_chart1, col_chart2 = st.columns(2)
    with col_chart1:
        render_comparison(df_filtered)
    with col_chart2:
        render_trend(selected, selected_months)

    # Detailansicht
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<h2>Detailansicht</h2>", unsafe_allow_html=True)
    render_detail(selected)

    # Export-Sektion am Seitenende
    render_export_section(df_filtered)

    page_footer()

if __name__ == "__main__":
    main()

if __name__ == "__main__":
    main()