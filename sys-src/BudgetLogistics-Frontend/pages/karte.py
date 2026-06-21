"""
Seite: Schiffspositionen

Visualisiert AIS-Schiffspositionen in der Nordsee auf zwei Arten:
    1. Heatmap       
    2. Einzelschiffe 
"""

import sys
import os

import pandas as pd
import streamlit as st
import plotly.express as px

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from style import apply_global_css, kpi_card, page_footer
from data.athena import get_real_ship_positions

st.set_page_config(page_title="Schiffspositionen – BudgetLogistics", layout="wide")
apply_global_css()

MAP_CENTER = {"lat": 56, "lon": 9}
MAP_ZOOM   = 4
MAP_STYLE  = "carto-darkmatter"


def fetch_ship_positions() -> pd.DataFrame:
    """Gibt die aktuellen AIS-Schiffspositionen zurück."""
    return get_real_ship_positions()


def render_sidebar() -> str:
    """Rendert den Kartentyp-Selektor und gibt die Auswahl zurück."""
    with st.sidebar:
        st.markdown("<h2>Darstellung</h2>", unsafe_allow_html=True)

        chart_type = st.radio(
            label="Kartentyp",
            options=["Heatmap", "Einzelschiffe"],
        )

    return chart_type


def render_kpis(df):
    """Zeigt aggregierte Kennzahlen über den aktuellen Schiffsdatensatz."""
    col1, col2, col3 = st.columns(3)
    with col1:
        kpi_card("Schiffe erfasst", str(len(df)))
    with col2:
        kpi_card("Durchschn. Geschwindigkeit", f"{df['speed'].mean():.1f} kn")
    with col3:
        kpi_card("Max. Geschwindigkeit", f"{df['speed'].max():.1f} kn")


def render_heatmap(df):
    """Zeigt eine Dichte-Heatmap der Schiffspositionen gewichtet nach Geschwindigkeit."""
    fig = px.density_mapbox(
        df,
        lat="lat",
        lon="lon",
        z="speed",
        radius=20,
        center=MAP_CENTER,
        zoom=MAP_ZOOM,
        mapbox_style=MAP_STYLE,
        color_continuous_scale="Viridis",
        labels={"speed": "Geschwindigkeit (kn)"},
    )
    fig.update_layout(
        paper_bgcolor="#0F1B2D",
        margin=dict(t=16, b=16, l=0, r=0),
        coloraxis_colorbar_title="Geschw. (kn)",
    )
    st.plotly_chart(fig, use_container_width=True)


def render_scatter(df):
    """Zeigt jeden Schiffsdatensatz als einzelnen Punkt mit Name und Geschwindigkeit."""
    fig = px.scatter_mapbox(
        df,
        lat="lat",
        lon="lon",
        hover_name="vessel",
        color="speed",
        color_continuous_scale="Viridis",
        size_max=8,
        zoom=MAP_ZOOM,
        center=MAP_CENTER,
        mapbox_style=MAP_STYLE,
        labels={"speed": "Geschwindigkeit (kn)"},
    )
    fig.update_layout(
        paper_bgcolor="#0F1B2D",
        margin=dict(t=16, b=16, l=0, r=0),
        coloraxis_colorbar_title="Geschw. (kn)",
    )
    st.plotly_chart(fig, use_container_width=True)


def main():
    """Steuert den vollständigen Aufbau der Karten-Seite."""
    st.markdown("<h1>Schiffspositionen</h1>", unsafe_allow_html=True)
    st.markdown(
        '<p style="color:#94A3B8;font-size:0.875rem;margin-top:0;">AIS-Positionen in der Nordsee-Region</p>',
        unsafe_allow_html=True,
    )

    chart_type = render_sidebar()
    df         = fetch_ship_positions()

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<h2>Überblick</h2>", unsafe_allow_html=True)
    render_kpis(df)

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown(
        f'<h2>{"Dichte-Heatmap" if chart_type == "Heatmap" else "Einzelschiffe"}</h2>',
        unsafe_allow_html=True,
    )

    if chart_type == "Heatmap":
        render_heatmap(df)
    else:
        render_scatter(df)

    page_footer()


main()