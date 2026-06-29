import streamlit as st

ACCENT      = "#2563EB"
ACCENT_SOFT = "#1E3A5F"
BG_CARD     = "#1E2D3D"
TEXT_MAIN   = "#E2E8F0"
TEXT_SUB    = "#94A3B8"
SUCCESS     = "#22C55E"
WARNING     = "#F59E0B"
DANGER      = "#EF4444"

PLOTLY_TEMPLATE = "plotly_dark"
PLOTLY_PAPER_BG = "#0F1B2D"
PLOTLY_PLOT_BG  = "#0F1B2D"
PLOTLY_FONT     = dict(family="Inter, sans-serif", color=TEXT_MAIN)
PLOTLY_GRID     = "#1E2D3D"


def apply_global_css():
    """Sozusagen das CSS des Streamlits
    """
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
            background-color: #0F1B2D;
            color: #E2E8F0;
        }

        /* Globaler Tech-Netzwerk-Hintergrund für alle Seiten */
        [data-testid="stAppViewContainer"] {
            background-color: #0B132B !important;
            background-image: 
                radial-gradient(at 20% 20%, rgba(37, 99, 235, 0.15) 0px, transparent 50%),
                radial-gradient(at 80% 80%, rgba(30, 58, 95, 0.25) 0px, transparent 50%),
                linear-gradient(rgba(255, 255, 255, 0.03) 1px, transparent 1px),
                linear-gradient(90deg, rgba(255, 255, 255, 0.03) 1px, transparent 1px) !important;
            background-size: 100% 100%, 100% 100%, 40px 40px, 40px 40px !important;
            background-attachment: fixed !important;
        }
        
        /* Macht den transparenten Streamlit-Überzug unsichtbar */
        [data-testid="stHeader"], [data-testid="stApp"] {
            background: transparent !important;
        }

        /* Textschatten für maximale Lesbarkeit über den Linien */
        .stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp span {
            text-shadow: 1px 1px 3px rgba(0, 0, 0, 0.9) !important;
        }

        /* Hauptcontainer */
        .block-container {
            padding: 2rem 2.5rem 4rem 2.5rem;
            max-width: 1400px;
        }

        /* Seitentitel */
        h1 {
            font-size: 1.6rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: #E2E8F0;
            margin-bottom: 0.25rem;
        }

        h2 {
            font-size: 1rem;
            font-weight: 600;
            color: #94A3B8;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            margin-top: 2rem;
            margin-bottom: 1rem;
        }

        /* KPI-Kacheln */
        .kpi-card {
            background: #1E2D3D;
            border: 1px solid #1E3A5F;
            border-radius: 8px;
            padding: 1.25rem 1.5rem;
        }

        .kpi-label {
            font-size: 0.72rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.1em;
            color: #94A3B8;
            margin-bottom: 0.4rem;
        }

        .kpi-value {
            font-family: 'JetBrains Mono', monospace;
            font-size: 2rem;
            font-weight: 600;
            color: #E2E8F0;
            line-height: 1;
        }

        .kpi-value.good  { color: #22C55E; }
        .kpi-value.warn  { color: #F59E0B; }
        .kpi-value.bad   { color: #EF4444; }

        /* Trennlinie */
        hr {
            border: none;
            border-top: 1px solid #1E3A5F;
            margin: 1.75rem 0;
        }

        /* Sidebar Navigations-Namen automatisch kapitalisieren */
        [data-testid="stSidebarNav"] span {
            text-transform: capitalize !important;
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background-color: #0A1628;
            border-right: 1px solid #1E3A5F;
        }

        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3 {
            font-size: 0.75rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.1em;
            color: #94A3B8;
        }

        /* Tabs */
        [data-testid="stTabs"] button {
            font-size: 0.8rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.07em;
            color: #94A3B8;
        }

        [data-testid="stTabs"] button[aria-selected="true"] {
            color: #2563EB;
            border-bottom-color: #2563EB;
        }

        /* Dataframe */
        [data-testid="stDataFrame"] {
            border: 1px solid #1E3A5F;
            border-radius: 8px;
        }

        /* Buttons */
        [data-testid="stDownloadButton"] button {
            background: #2563EB;
            color: #fff;
            border: none;
            font-size: 0.8rem;
            font-weight: 600;
            letter-spacing: 0.05em;
            border-radius: 6px;
        }

        /* Info-Box */
        [data-testid="stInfo"] {
            background: #1E2D3D;
            border-left: 3px solid #2563EB;
            border-radius: 0 6px 6px 0;
            font-size: 0.8rem;
            color: #94A3B8;
        }

        /* Footer */
        .footer {
            font-size: 0.72rem;
            color: #475569;
            text-align: center;
            margin-top: 3rem;
        }

        /* kleine Animation */
        /* Das * sorgt dafür, dass auch alle Überschriften und Texte im Link sauber bleiben */
        .dashboard-card-link, 
        .dashboard-card-link:hover, 
        .dashboard-card-link * {
            text-decoration: none !important;
            color: inherit !important;
        }

        .dashboard-card-link {
            display: block;
            width: 100%;
        }

        .dashboard-card {
            background-color: #111F32;
            border: 1px solid #1E3A5F;
            border-radius: 12px;
            padding: 2.5rem 1.75rem;
            height: 640px;
            display: flex;
            flex-direction: column;
            align-items: center;
            text-align: center;
            justify-content: flex-start;
            overflow: hidden;
            cursor: pointer;
            
            /* Sanfter Übergang beim Reingehn UND Rausgehn */
            transition: transform 0.3s ease-in-out, 
                        background-color 0.3s ease-in-out, 
                        border-color 0.3s ease-in-out, 
                        box-shadow 0.3s ease-in-out;
            transform-origin: center;
        }

        .dashboard-card-desc {
            color: #94A3B8;
            font-size: 0.85rem;
            line-height: 1.6;
            margin: 0;
            text-align: left;
            width: 100%;
            flex-grow: 1;
            display: -webkit-box;
            -webkit-line-clamp: 7;
            -webkit-box-orient: vertical;
            overflow: hidden;
        }

        /* Zustand WÄHREND des Hoverns */
        .dashboard-card:hover {
        //Soll größer werden und die Farbe ändern beim Hovern
            transform: scale(1.04);          
            background-color: #172A46;      
            border-color: #2563EB;          
            box-shadow: 0 15px 30px rgba(0, 0, 0, 0.4); 
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def kpi_card(label: str, value: str, tone: str = ""):
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value {tone}">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def page_footer():
    st.markdown(
        '<div class="footer">BudgetLogistics &middot; OTH Amberg-Weiden &middot; 2026</div>',
        unsafe_allow_html=True,
    )


def plotly_layout(fig, title: str = ""):
    fig.update_layout(
        title=dict(text=title, font=dict(size=13, color=TEXT_MAIN)),
        paper_bgcolor=PLOTLY_PAPER_BG,
        plot_bgcolor=PLOTLY_PLOT_BG,
        font=PLOTLY_FONT,
        margin=dict(t=48, b=24, l=8, r=8),
        xaxis=dict(gridcolor=PLOTLY_GRID, linecolor=PLOTLY_GRID),
        yaxis=dict(gridcolor=PLOTLY_GRID, linecolor=PLOTLY_GRID),
    )
    return fig