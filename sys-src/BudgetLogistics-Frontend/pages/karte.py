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
import plotly.graph_objects as go

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from style import apply_global_css, kpi_card, page_footer
from data.athena import get_real_ship_positions

st.set_page_config(page_title="Schiffspositionen – BudgetLogistics", layout="wide")
apply_global_css()

MAP_CENTER = {"lat": 56, "lon": 9}
MAP_ZOOM   = 4
MAP_STYLE  = "carto-darkmatter"

SPEED_CATEGORIES = {
    "Liegend / Ankern":  (0.0, 0.5),
    "Manövrieren":       (0.5, 3.0),
    "Langsame Fahrt":    (3.0, 8.0),
    "Normale Fahrt":     (8.0, 14.0),
    "Schnelle Fahrt":    (14.0, 999.0),
}


def fetch_ship_positions() -> pd.DataFrame:
    """Gibt die aktuellen AIS-Schiffspositionen zurück."""
    return get_real_ship_positions()


def classify_speed(speed: float) -> str:
    """Ordnet einen Geschwindigkeitswert einer Fahrzustand-Kategorie zu."""
    for label, (low, high) in SPEED_CATEGORIES.items():
        if low <= speed < high:
            return label
    return "Schnelle Fahrt"


def apply_filters(df: pd.DataFrame, vessel_search: str, selected_states: list) -> pd.DataFrame:
    """Filtert den Positions-DataFrame nach Vessel-Name und Fahrzustand."""
    df = df.copy()
    df["fahrzustand"] = df["speed"].apply(classify_speed)
    if vessel_search:
        df = df[df["vessel"].str.contains(vessel_search, case=False, na=False)]
    if selected_states:
        df = df[df["fahrzustand"].isin(selected_states)]
    return df


def render_sidebar() -> tuple:
    """Rendert den Kartentyp-Selektor sowie Filter und gibt die Auswahl zurück."""
    with st.sidebar:
        st.markdown("<h2>Darstellung</h2>", unsafe_allow_html=True)

        chart_type = st.radio(
            label="Kartentyp",
            options=["Heatmap", "Einzelschiffe"],
        )

        st.markdown("---")
        st.markdown("<h2>Filter</h2>", unsafe_allow_html=True)

        vessel_search = st.text_input(
            "Schiff suchen",
            placeholder="z.B. EVER GIVEN",
            help="Filtert die Karte auf Schiffe, deren Name den Suchbegriff enthält.",
        )

        st.markdown("**Fahrzustand**")
        selected_states = st.multiselect(
            label="Fahrzustand",
            options=list(SPEED_CATEGORIES.keys()),
            default=list(SPEED_CATEGORIES.keys()),
        )

    return chart_type, vessel_search, selected_states


def render_kpis(df_full: pd.DataFrame, df_filtered: pd.DataFrame):
    """Zeigt aggregierte Kennzahlen über den aktuellen Schiffsdatensatz."""
    ankernde  = df_filtered[df_filtered["speed"] < 0.5]
    avg_speed = df_filtered["speed"].mean() if not df_filtered.empty else 0.0
    max_speed = df_filtered["speed"].max() if not df_filtered.empty else 0.0

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        kpi_card("Schiffe (gefiltert)", f"{len(df_filtered)} / {len(df_full)}")
    with col2:
        kpi_card("Ankernde Schiffe", str(len(ankernde)))
    with col3:
        kpi_card("Durchschn. Geschwindigkeit", f"{avg_speed:.1f} kn")
    with col4:
        kpi_card("Max. Geschwindigkeit", f"{max_speed:.1f} kn")


def render_speed_distribution(df: pd.DataFrame):
    """Zeigt ein Balkendiagramm der Fahrzustand-Verteilung im gefilterten Dataset."""
    if df.empty:
        return

    df = df.copy()
    df["fahrzustand"] = df["speed"].apply(classify_speed)
    counts = df["fahrzustand"].value_counts().reindex(list(SPEED_CATEGORIES.keys()), fill_value=0).reset_index()
    counts.columns = ["Fahrzustand", "Anzahl"]

    color_map = {
        "Liegend / Ankern": "#64748B",
        "Manövrieren":      "#38BDF8",
        "Langsame Fahrt":   "#34D399",
        "Normale Fahrt":    "#FBBF24",
        "Schnelle Fahrt":   "#EF4444",
    }

    fig = px.bar(
        counts,
        x="Fahrzustand",
        y="Anzahl",
        color="Fahrzustand",
        color_discrete_map=color_map,
        labels={"Anzahl": "Anzahl Schiffe"},
    )
    fig.update_layout(
        paper_bgcolor="#0F1B2D",
        plot_bgcolor="#0F1B2D",
        font_color="#CBD5E1",
        showlegend=False,
        margin=dict(t=32, b=16, l=0, r=0),
        title=dict(text="Fahrzustand-Verteilung", font=dict(color="#F8FAFC", size=14)),
        xaxis=dict(gridcolor="#1E2D3D"),
        yaxis=dict(gridcolor="#1E2D3D"),
    )
    st.plotly_chart(fig, use_container_width=True)


def render_heatmap(df: pd.DataFrame):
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


def render_scatter(df: pd.DataFrame, highlight_vessel: str = ""):
    """Zeigt jeden Schiffsdatensatz als einzelnen Punkt mit Name und Geschwindigkeit.
    
    Hebt gesuchte Schiffe farblich hervor, wenn ein Suchbegriff aktiv ist.
    """
    df = df.copy()
    df["fahrzustand"] = df["speed"].apply(classify_speed)

    if highlight_vessel:
        df_normal    = df[~df["vessel"].str.contains(highlight_vessel, case=False, na=False)]
        df_highlight = df[df["vessel"].str.contains(highlight_vessel, case=False, na=False)]

        fig = go.Figure()

        if not df_normal.empty:
            fig.add_trace(go.Scattermapbox(
                lat=df_normal["lat"],
                lon=df_normal["lon"],
                mode="markers",
                marker=dict(size=6, color="#475569", opacity=0.5),
                text=df_normal["vessel"],
                hovertemplate="<b>%{text}</b><br>Speed: %{customdata:.1f} kn<extra></extra>",
                customdata=df_normal["speed"],
                name="Andere Schiffe",
            ))

        if not df_highlight.empty:
            fig.add_trace(go.Scattermapbox(
                lat=df_highlight["lat"],
                lon=df_highlight["lon"],
                mode="markers",
                marker=dict(size=14, color="#F59E0B", opacity=1.0),
                text=df_highlight["vessel"],
                hovertemplate="<b>%{text}</b><br>Speed: %{customdata:.1f} kn<extra></extra>",
                customdata=df_highlight["speed"],
                name=f"Treffer: {highlight_vessel}",
            ))

        fig.update_layout(
            mapbox=dict(style=MAP_STYLE, center=MAP_CENTER, zoom=MAP_ZOOM),
            paper_bgcolor="#0F1B2D",
            margin=dict(t=16, b=16, l=0, r=0),
            legend=dict(font=dict(color="#CBD5E1"), bgcolor="#0F1B2D"),
        )

        if not df_highlight.empty:
            fig.update_layout(mapbox_center={
                "lat": df_highlight["lat"].mean(),
                "lon": df_highlight["lon"].mean(),
            }, mapbox_zoom=6)

    else:
        fig = px.scatter_mapbox(
            df,
            lat="lat",
            lon="lon",
            hover_name="vessel",
            hover_data={"speed": ":.1f", "fahrzustand": True},
            color="speed",
            color_continuous_scale="Viridis",
            size_max=8,
            zoom=MAP_ZOOM,
            center=MAP_CENTER,
            mapbox_style=MAP_STYLE,
            labels={"speed": "Geschwindigkeit (kn)", "fahrzustand": "Fahrzustand"},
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

    df_full = fetch_ship_positions()

    chart_type, vessel_search, selected_states = render_sidebar()

    df_filtered = apply_filters(df_full, vessel_search, selected_states)

    if df_filtered.empty:
        st.warning("Keine Schiffe entsprechen den gewählten Filtern.")

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<h2>Überblick</h2>", unsafe_allow_html=True)
    render_kpis(df_full, df_filtered)

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown(
        f'<h2>{"Dichte-Heatmap" if chart_type == "Heatmap" else "Einzelschiffe"}</h2>',
        unsafe_allow_html=True,
    )

    if not df_filtered.empty:
        col_map, col_dist = st.columns([3, 1])
        with col_map:
            if chart_type == "Heatmap":
                render_heatmap(df_filtered)
            else:
                render_scatter(df_filtered, vessel_search)
        with col_dist:
            render_speed_distribution(df_filtered)
    else:
        st.info("Bitte Filter anpassen, um Schiffe anzuzeigen.")

    if vessel_search and not df_filtered.empty:
        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown(f'<h2>Suchergebnisse f&uuml;r &bdquo;{vessel_search}&ldquo;</h2>', unsafe_allow_html=True)
        display_df = df_filtered[["vessel", "speed", "lat", "lon", "fahrzustand"]].rename(columns={
            "vessel":      "Schiffsname",
            "speed":       "Geschwindigkeit (kn)",
            "lat":         "Breitengrad",
            "lon":         "Längengrad",
            "fahrzustand": "Fahrzustand",
        })
        st.dataframe(display_df, use_container_width=True, height=280)

    page_footer()


main()