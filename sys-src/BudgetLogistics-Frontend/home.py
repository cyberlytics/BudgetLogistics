"""
BudgetLogistics: Einstiegspunkt der Streamlit-Anwendung.

Dient ausschliesslich als Startseite mit Projektbeschreibung
und Navigation zu den drei Analyseseiten.
"""

import streamlit as st
from style import apply_global_css, page_footer

st.set_page_config(
    page_title="BudgetLogistics",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_global_css()

st.markdown("<h1>BudgetLogistics</h1>", unsafe_allow_html=True)
st.markdown(
    '<p style="color:#94A3B8;font-size:0.9rem;margin-top:0;">Serverlose Big-Data-Pipeline zur Analyse globaler Transportdaten auf AWS</p>',
    unsafe_allow_html=True,
)

st.markdown("<hr>", unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(
        """
        <div class="kpi-card" style="height:120px;">
            <div class="kpi-label">Seite 1</div>
            <div style="font-size:1rem;font-weight:600;color:#E2E8F0;margin-top:0.5rem;">Carrier-Pünktlichkeit</div>
            <div style="font-size:0.8rem;color:#94A3B8;margin-top:0.4rem;">Zuverlässigkeit der Logistikpartner analysieren</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col2:
    st.markdown(
        """
        <div class="kpi-card" style="height:120px;">
            <div class="kpi-label">Seite 2</div>
            <div style="font-size:1rem;font-weight:600;color:#E2E8F0;margin-top:0.5rem;">Schiffspositionen</div>
            <div style="font-size:0.8rem;color:#94A3B8;margin-top:0.4rem;">AIS-Positionen auf der Karte visualisieren</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col3:
    st.markdown(
        """
        <div class="kpi-card" style="height:120px;">
            <div class="kpi-label">Seite 3</div>
            <div style="font-size:1rem;font-weight:600;color:#E2E8F0;margin-top:0.5rem;">Rohdaten</div>
            <div style="font-size:0.8rem;color:#94A3B8;margin-top:0.4rem;">AIS-Datensätze durchsuchen und exportieren</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<hr>", unsafe_allow_html=True)

page_footer()