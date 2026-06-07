"""
Einstiegspunkt der Streamlit-Anwendung.
"""

import streamlit as st

st.set_page_config(
    page_title="BudgetLogistics",
    layout="wide",
)

st.title("BudgetLogistics")
st.caption("Serverlose Big-Data-Pipeline auf AWS · AIS-Schiffsdaten")

st.markdown("""
Willkommen im BudgetLogistics Analyse-Dashboard.

Wähle links eine Seite aus:

- **📊 Carrier-Pünktlichkeit**  Zuverlässigkeit von Logistikpartnern analysieren
- **🗺️ Schiffspositionen**  AIS-Positionen auf der Karte visualisieren
- **📋 Rohdaten**  Rohe AIS-Datensätze durchsuchen und exportieren
""")

st.divider()
st.caption("BudgetLogistics · OTH Amberg-Weiden · CyberLytics-Lab · 2026")