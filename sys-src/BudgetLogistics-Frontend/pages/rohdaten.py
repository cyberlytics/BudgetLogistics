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


def fetch_raw_ais_records() -> pd.DataFrame:
    """Gibt die unverarbeiteten AIS-Rohdatensätze aus dem Data Lake zurück."""
    return get_real_raw_ais_records()


def render_sidebar() -> tuple:
    """Rendert Status-Filter und Freitextsuche, gibt beide Werte zurück."""
    with st.sidebar:
        st.markdown("<h2>Filter</h2>", unsafe_allow_html=True)

        status = st.selectbox("Status", options=STATUS_OPTIONS)

        search = st.text_input("Carrier suchen", placeholder="z.B. Maersk")

    return status, search


def apply_filters(df, status: str, search: str):
    """Filtert den Rohdaten-DataFrame nach Status und Carrier-Suchbegriff.

    Bei leerem Suchbegriff wird kein Carrier-Filter angewendet.
    Bei Status 'Alle' wird kein Statusfilter angewendet.
    """
    if status != "Alle":
        df = df[df["status"] == status]

    if search:
        df = df[df["carrier"].str.contains(search, case=False)]

    return df


def render_kpis(df_raw, df_filtered):
    """Zeigt Kennzahlen über den gefilterten und gesamten Datensatz."""
    verspätet = df_filtered[df_filtered["status"] == "Verspätet"]
    avg_delay  = df_filtered["delay_min"].mean()

    delay_tone = "good" if avg_delay < 15 else ("warn" if avg_delay < 35 else "bad")

    col1, col2, col3 = st.columns(3)
    with col1:
        kpi_card("Datensätze gefunden", str(len(df_filtered)))
    with col2:
        kpi_card("Davon verspätet", str(len(verspätet)))
    with col3:
        kpi_card("Durchschn. Verspätung", f"{avg_delay:.0f} min", delay_tone)


def render_table(df):
    """Zeigt den gefilterten DataFrame als interaktive Tabelle."""
    st.dataframe(df, use_container_width=True, height=420)


def render_export(df):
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

    status, search = render_sidebar()

    df_raw      = fetch_raw_ais_records()
    df_filtered = apply_filters(df_raw, status, search)

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<h2>Überblick</h2>", unsafe_allow_html=True)
    render_kpis(df_raw, df_filtered)

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<h2>Datensätze</h2>", unsafe_allow_html=True)
    render_table(df_filtered)

    st.markdown("<hr>", unsafe_allow_html=True)
    render_export(df_filtered)

    page_footer()


if __name__ == "__main__":
    main()