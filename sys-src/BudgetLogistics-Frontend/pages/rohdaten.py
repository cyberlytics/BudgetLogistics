"""
Seite: Rohdaten

Zeigt die unverarbeiteten AIS-Datensätze aus dem S3 Data Lake.
Unterstützt Filterung nach Status und Carrier-Suchbegriff sowie CSV-Export.
"""

import sys
import os

import pandas as pd
import streamlit as st

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from style import apply_global_css, kpi_card, page_footer
from data.athena import get_real_raw_ais_records

st.set_page_config(page_title="Rohdaten – BudgetLogistics", layout="wide")
apply_global_css()

STATUS_OPTIONS = ["Alle", "Pünktlich", "Verspätet"]

ALL_COLUMNS = {
    "fahrt_id":        "Fahrt-ID",
    "carrier":         "Carrier",
    "route":           "Route",
    "geplant_ankunft": "Geplante Ankunft",
    "actual_ankunft":  "Tatsächliche Ankunft",
    "delay_min":       "Verspätung (min)",
    "status":          "Status",
}


def fetch_raw_ais_records() -> pd.DataFrame:
    """Gibt die unverarbeiteten AIS-Rohdatensätze aus dem Data Lake zurück."""
    return get_real_raw_ais_records()


def render_sidebar(df_full: pd.DataFrame) -> tuple:
    """Rendert Status-Filter, Freitextsuche und weitere Filter, gibt alle Werte zurück."""
    all_routes    = sorted(df_full["route"].dropna().unique().tolist())
    delay_min_val = int(df_full["delay_min"].min())
    delay_max_val = int(df_full["delay_min"].max())

    with st.sidebar:
        st.markdown("<h2>Filter</h2>", unsafe_allow_html=True)

        status = st.selectbox("Status", options=STATUS_OPTIONS)

        search = st.text_input("Carrier suchen", placeholder="z.B. Maersk")

        st.markdown("---")

        selected_routes = st.multiselect(
            label="Routen",
            options=all_routes,
            default=all_routes,
            help="Nur Fahrten auf den gewählten Routen anzeigen.",
        )

        st.markdown("---")

        delay_range = st.slider(
            label="Verspätung (min)",
            min_value=delay_min_val,
            max_value=max(delay_max_val, 1),
            value=(delay_min_val, delay_max_val),
            step=1,
        )

        st.markdown("---")

        st.markdown("**Sichtbare Spalten**")
        selected_cols = st.multiselect(
            label="Spalten anzeigen",
            options=list(ALL_COLUMNS.keys()),
            default=list(ALL_COLUMNS.keys()),
            format_func=lambda c: ALL_COLUMNS[c],
        )

    return status, search, selected_routes, delay_range, selected_cols


def apply_filters(df: pd.DataFrame, status: str, search: str,
                  selected_routes: list, delay_range: tuple) -> pd.DataFrame:
    """Filtert den Rohdaten-DataFrame nach Status, Carrier-Suchbegriff, Routen und Verspätungsbereich.

    Bei leerem Suchbegriff wird kein Carrier-Filter angewendet.
    Bei Status 'Alle' wird kein Statusfilter angewendet.
    """
    if status != "Alle":
        df = df[df["status"] == status]

    if search:
        df = df[df["carrier"].str.contains(search, case=False, na=False)]

    if selected_routes:
        df = df[df["route"].isin(selected_routes)]

    df = df[(df["delay_min"] >= delay_range[0]) & (df["delay_min"] <= delay_range[1])]

    return df


def render_kpis(df_raw: pd.DataFrame, df_filtered: pd.DataFrame):
    """Zeigt Kennzahlen über den gefilterten und gesamten Datensatz."""
    verspätet  = df_filtered[df_filtered["status"] == "Verspätet"]
    avg_delay  = df_filtered["delay_min"].mean() if not df_filtered.empty else 0.0

    delay_tone = "good" if avg_delay < 15 else ("warn" if avg_delay < 35 else "bad")

    ontime_pct = (df_filtered["status"] == "Pünktlich").mean() * 100 if not df_filtered.empty else 0.0
    ontime_tone = "good" if ontime_pct > 90 else ("warn" if ontime_pct > 75 else "bad")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        kpi_card("Datensätze gefunden", f"{len(df_filtered)} / {len(df_raw)}")
    with col2:
        kpi_card("Davon verspätet", str(len(verspätet)))
    with col3:
        kpi_card("Durchschn. Verspätung", f"{avg_delay:.0f} min", delay_tone)
    with col4:
        kpi_card("Pünktlichkeitsquote", f"{ontime_pct:.0f} %", ontime_tone)


def render_table(df: pd.DataFrame, selected_cols: list):
    """Zeigt den gefilterten DataFrame mit den gewählten Spalten als interaktive Tabelle."""
    cols_to_show = [c for c in selected_cols if c in df.columns]

    if not cols_to_show:
        st.info("Bitte mindestens eine Spalte auswählen.")
        return

    display_df = df[cols_to_show].rename(columns=ALL_COLUMNS)
    st.dataframe(display_df, use_container_width=True, height=420)


def render_route_summary(df: pd.DataFrame):
    """Zeigt eine Aggregationstabelle der Verspätung pro Route."""
    if df.empty or "route" not in df.columns:
        return

    summary = (
        df.groupby("route")
        .agg(
            Fahrten=("fahrt_id", "count"),
            Verspätet=("status", lambda x: (x == "Verspätet").sum()),
            Avg_Verspätung_min=("delay_min", "mean"),
            Max_Verspätung_min=("delay_min", "max"),
        )
        .reset_index()
        .rename(columns={
            "route":              "Route",
            "Avg_Verspätung_min": "Ø Verspätung (min)",
            "Max_Verspätung_min": "Max. Verspätung (min)",
        })
    )

    summary["Ø Verspätung (min)"] = summary["Ø Verspätung (min)"].round(0).astype(int)
    summary["Pünktlichkeit %"] = (
        ((summary["Fahrten"] - summary["Verspätet"]) / summary["Fahrten"] * 100)
        .round(0)
        .astype(int)
    )

    summary = summary.sort_values("Ø Verspätung (min)", ascending=False)

    st.dataframe(summary, use_container_width=True, height=220)


def render_export(df: pd.DataFrame):
    """Stellt den aktuell gefilterten Datensatz als CSV-Download bereit."""
    st.download_button(
        label="CSV exportieren",
        data=df.to_csv(index=False),
        file_name="budgetlogistics_rohdaten.csv",
        mime="text/csv",
    )


def main():
    """Steuert den vollständigen Aufbau der Rohdaten-Seite."""
    st.markdown("<h1>Rohdaten</h1>", unsafe_allow_html=True)
    st.markdown(
        '<p style="color:#94A3B8;font-size:0.875rem;margin-top:0;">Unverarbeitete AIS-Datensätze aus dem S3 Data Lake</p>',
        unsafe_allow_html=True,
    )

    df_raw = fetch_raw_ais_records()

    status, search, selected_routes, delay_range, selected_cols = render_sidebar(df_raw)

    df_filtered = apply_filters(df_raw, status, search, selected_routes, delay_range)

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<h2>Überblick</h2>", unsafe_allow_html=True)
    render_kpis(df_raw, df_filtered)

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<h2>Datensätze</h2>", unsafe_allow_html=True)

    if df_filtered.empty:
        st.warning("Keine Datensätze entsprechen den gewählten Filtern.")
    else:
        render_table(df_filtered, selected_cols)

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<h2>Verspätung nach Route</h2>", unsafe_allow_html=True)
    st.markdown(
        '<p style="color:#94A3B8;font-size:0.85rem;margin-top:0;">Aggregierte Kennzahlen für die aktuell gefilterten Datensätze</p>',
        unsafe_allow_html=True,
    )
    render_route_summary(df_filtered)

    st.markdown("<hr>", unsafe_allow_html=True)
    render_export(df_filtered)

    page_footer()


if __name__ == "__main__":
    main()