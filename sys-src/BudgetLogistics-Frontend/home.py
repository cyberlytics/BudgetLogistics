import sys
import os
import base64
import streamlit as st

# Pfad hinzufügen für die korrekte Modulauflösung
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from style import apply_global_css, page_footer

# Seitenleiste standardmäßig geschlossen initialisieren
st.set_page_config(
    page_title="BudgetLogistics - Strategische Plattformübersicht des Nordatlantiks", 
    layout="wide",
    initial_sidebar_state="collapsed"
)
apply_global_css()

# Absoluter(!!) Pfad 
IMAGE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Bilder", "Homepage")

def load_local_image_base64(filename_without_ext):
    """Sucht das Bild im Ordner und wandelt es für das HTML-Template in Base64 um. Streamlit Gründe"""
    for ext in [".png", ".jpg", ".jpeg", ".PNG", ".JPG", ".JPEG"]:
        file_path = os.path.join(IMAGE_DIR, f"{filename_without_ext}{ext}")
        if os.path.exists(file_path):
            try:
                with open(file_path, "rb") as image_file:
                    encoded_string = base64.b64encode(image_file.read()).decode()
                mime_type = "jpeg" if "jpg" in ext.lower() else "png"
                return f"data:image/{mime_type};base64,{encoded_string}"
            except Exception:
                return ""
    return ""

# Bilder laden
img_carrier = load_local_image_base64("Carrierhomepage")
img_location = load_local_image_base64("LocationHomepage")
img_rohdaten = load_local_image_base64("Rohdaten")

# Zentrierter Titel- und Untertitelbereich
st.markdown("""
<div style="text-align: center; margin-top: 1.5rem; margin-bottom: 2rem;">
    <h1 style="font-size: 2.4rem; font-weight: 700; color: #FFFFFF; margin-bottom: 0.5rem;">
        BudgetLogistics &mdash; Strategische Plattformübersicht
    </h1>
    <p style="color: #94A3B8; font-size: 1.05rem; max-width: 800px; margin: 0 auto;">
        Validierung operativer Exzellenz und datengestützte Optimierung der globalen Lieferkette.
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown("<hr style='border-color: #1E2D3D; margin-bottom: 2.5rem;'>", unsafe_allow_html=True)

# 3 Spalten für die Feature-Karten
col1, col2, col3 = st.columns(3)

# Das saubere Template dockt direkt an das überarbeitete CSS in style.py an
card_template = (
    '<a href="{link}" class="dashboard-card-link">'
    '<div class="dashboard-card">'
    '<div style="display: flex; flex-direction: column; align-items: center; width: 100%;">'
    '<div style="background: #1E3A5F; color: #38BDF8; font-size: 0.75rem; font-weight: 600; padding: 0.35rem 1.25rem; border-radius: 20px; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 1.5rem; display: inline-block;">{badge}</div>'
    '<h3 style="font-size: 1.35rem; font-weight: 600; color: #F8FAFC; margin: 0 0 0.5rem 0;">{title}</h3>'
    '<p style="color: #60A5FA; font-size: 0.95rem; font-weight: 500; font-style: italic; margin: 0 0 1.5rem 0; line-height: 1.4;">&bdquo;{slogan}&ldquo;</p>'
    '<div style="margin: 0.5rem 0 1.5rem 0; display: flex; justify-content: center; align-items: center; width: 100%; height: 220px;">'
    '<img src="{image_data}" style="max-height: 220px; max-width: 100%; object-fit: contain; border-radius: 8px;" alt="{title}" />'
    '</div>'
    '</div>'
    '<p style="color: #94A3B8; font-size: 0.85rem; line-height: 1.6; margin: 0; text-align: left; width: 100%;">{desc}</p>'
    '</div>'
    '</a>'
)

with col1:
    st.markdown(card_template.format(
        link="/carrier",
        badge="Performance & Qualität",
        title="Carrier-Pünktlichkeit",
        slogan="Leistung sichern, Markenvertrauen stärken.",
        image_data=img_carrier,
        desc="Analysieren Sie die Liefertreue und Transportwege Ihrer Logistikpartner auf Basis von Realdaten. Erkennen Sie systematische Verzögerungen" \
        " sofort, um Service-Level-Agreements datengestützt zu verhandeln und die Verlässlichkeit der Lieferkette abzusichern."
    ), unsafe_allow_html=True)

with col2:
    st.markdown(card_template.format(
        link="/karte",
        badge="Transparenz & Tracking",
        title="Schiffspositionen",
        slogan="Sichtbarkeit schafft strategische Handlungsfähigkeit.",
        image_data=img_location,
        desc="Überwachen Sie nordatlantische Schiffsbewegungen über präzise" \
        " Geokoordinaten und Dichte-Heatmaps. Durch die lückenlose Verfolgung sichern" \
        " Sie die Transparenz ab und steuern bei Zwischenfällen proaktiv gegen, bevor operative Engpässe entstehen."
    ), unsafe_allow_html=True)

with col3:
    st.markdown(card_template.format(
        link="/rohdaten",
        badge="Datenbasis & Exploration",
        title="Rohdaten-Schnittstelle",
        slogan="Fundierte Datengrundlage für strategische Tiefe.",
        image_data=img_rohdaten,
        desc="Greifen Sie direkt auf die unverarbeiteten Datensätze" \
        " des S3 Data Lakes zu. Nutzen Sie flexible Such- und Exportfunktionen," \
        " um maßgeschneiderte Sonderanalysen durchzuführen und empirische Nachweise für langfristige Investitionsentscheidungen zu liefern."
    ), unsafe_allow_html=True)

st.markdown("<div style='margin-top: 3rem;'></div>", unsafe_allow_html=True)
page_footer()