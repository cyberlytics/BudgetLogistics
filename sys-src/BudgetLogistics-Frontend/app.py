"""
BudgetLogistics – Frontend Starter
Streamlit-App: Carrier-Pünktlichkeit & Routen-Karte
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import random

#Seitenkonfiguration
st.set_page_config(
    page_title="BudgetLogistics",
    layout="wide",
)

st.title("BudgetLogistics – Analyse-Dashboard")


# Sidebar
with st.sidebar:
    st.header("Filter")
    year = st.selectbox("Jahr", [2026, 2025, 2024], index=0)
    month = st.slider("Monat", 1, 12, (1, 12))
    carriers = st.multiselect(
        "Carrier (MMSI-Präfix)",
        options=["219", "220", "230", "265", "304"],
        default=["219", "220"],
    )
    st.divider()


# Mock-Daten
df_carriers = pd.DataFrame({
    "carrier": ["Maersk", "MSC", "CMA CGM", "Hapag-Lloyd", "OOCL",
                "Evergreen", "Yang Ming", "ONE", "PIL", "ZIM"],
    "avg_delay_min": [12, 34, 8, 52, 20, 15, 41, 27, 9, 60],
    "on_time_pct": [94, 78, 97, 65, 88, 92, 73, 83, 96, 55],
    "trips": [340, 280, 410, 190, 260, 310, 220, 270, 380, 150],
})

random.seed(42)
df_pos = pd.DataFrame([
    {
        "lat": 55 + random.uniform(-3, 5),
        "lon": 8 + random.uniform(-5, 10),
        "speed": round(random.uniform(0, 22), 1),
        "vessel": f"Vessel-{i:03d}",
    }
    for i in range(80)
])

# Tabs
tab1, tab2, tab3 = st.tabs(
    ["Carrier-Pünktlichkeit", "Schiffspositionen", "Rohdaten"]
)

with tab1:
    st.subheader("Top-10 Carrier nach Verspätung")
    fig = px.bar(
        df_carriers.sort_values("avg_delay_min", ascending=False),
        x="carrier",
        y="avg_delay_min",
        color="on_time_pct",
        color_continuous_scale="RdYlGn",
        labels={"avg_delay_min": "Ø Verspätung (min)", "carrier": "Carrier"},
        title="Carrier-Performance (Mock-Daten)",
    )
    fig.update_layout(coloraxis_colorbar_title="Pünktlichkeit %")
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.subheader("Schiffspositions-Heatmap (Nordsee)")
    fig2 = px.density_mapbox(
        df_pos,
        lat="lat",
        lon="lon",
        z="speed",
        radius=20,
        center={"lat": 56, "lon": 9},
        zoom=4,
        mapbox_style="carto-positron",
        labels={"speed": "Geschwindigkeit (kn)"},
        title="AIS-Positionen (Mock-Daten)",
    )
    st.plotly_chart(fig2, use_container_width=True)

with tab3:
    st.subheader("Rohdaten-Tabelle")
    st.dataframe(df_carriers, use_container_width=True)
    st.download_button(
        "⬇️ Als CSV exportieren",
        df_carriers.to_csv(index=False),
        file_name="carrier_performance.csv",
        mime="text/csv",
    )

# Footer
st.divider()
st.caption("BudgetLogistics · OTH Amberg-Weiden · 2026")