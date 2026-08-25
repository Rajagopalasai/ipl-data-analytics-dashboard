import streamlit as st
import plotly.graph_objects as go
import plotly.io as pio

# IPL Franchise Color Palette Map
TEAM_COLORS = {
    "Chennai Super Kings": "#FDB913",
    "Mumbai Indians": "#004BA0",
    "Royal Challengers Bengaluru": "#D81920",
    "Kolkata Knight Riders": "#3A225D",
    "Delhi Capitals": "#0078BC",
    "Rajasthan Royals": "#EA1A85",
    "Sunrisers Hyderabad": "#F26522",
    "Punjab Kings": "#DD1F2D",
    "Gujarat Titans": "#1C2951",
    "Lucknow Super Giants": "#00B4D8",
    "Deccan Chargers": "#4B92DB",
    "Gujarat Lions": "#E04F16",
    "Pune Warriors": "#2F9BE3",
    "Rising Pune Supergiants": "#9E1B4F",
    "Kochi Tuskers Kerala": "#6C2475"
}

DEFAULT_CHART_COLORS = [
    "#3B82F6", "#F59E0B", "#10B981", "#EC4899", "#8B5CF6", 
    "#06B6D4", "#F97316", "#E11D48", "#14B8A6", "#6366F1"
]

def get_team_color(team_name, fallback="#3B82F6"):
    return TEAM_COLORS.get(team_name, fallback)

def apply_custom_css():
    """Injects high-end sports analytics CSS theme with glassmorphism and IPL styling."""
    css = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Outfit', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }

    /* Background and containers */
    .stApp {
        background: radial-gradient(circle at 10% 20%, #0d1322 0%, #070a12 90%);
        color: #e2e8f0;
    }

    /* Main Header Title */
    .main-header {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 24px 30px;
        margin-bottom: 24px;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.5), 0 8px 10px -6px rgba(0, 0, 0, 0.4);
        display: flex;
        align-items: center;
        justify-content: space-between;
        position: relative;
        overflow: hidden;
    }

    .main-header::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -20%;
        width: 140%;
        height: 200%;
        background: radial-gradient(circle, rgba(59, 130, 246, 0.08) 0%, transparent 70%);
        pointer-events: none;
    }

    .main-header h1 {
        font-size: 2.2rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        background: linear-gradient(135deg, #ffffff 0%, #cbd5e1 50%, #f59e0b 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
    }

    .main-header p {
        color: #94a3b8;
        font-size: 0.95rem;
        margin: 4px 0 0 0;
    }

    /* KPI Glassmorphic Cards */
    .kpi-container {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
        gap: 16px;
        margin-bottom: 24px;
    }

    .kpi-card {
        background: linear-gradient(145deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 23, 42, 0.8) 100%);
        border: 1px solid rgba(255, 255, 255, 0.07);
        border-radius: 14px;
        padding: 16px 20px;
        position: relative;
        overflow: hidden;
        transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.25);
    }

    .kpi-card:hover {
        transform: translateY(-2px);
        border-color: rgba(245, 158, 11, 0.4);
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.4);
    }

    .kpi-title {
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #94a3b8;
        margin-bottom: 6px;
        display: flex;
        align-items: center;
        gap: 6px;
    }

    .kpi-value {
        font-size: 1.8rem;
        font-weight: 800;
        color: #f8fafc;
        line-height: 1.1;
        letter-spacing: -0.02em;
        font-family: 'Outfit', sans-serif;
    }

    .kpi-subtitle {
        font-size: 0.75rem;
        color: #64748b;
        margin-top: 4px;
    }

    .kpi-badge {
        display: inline-block;
        font-size: 0.7rem;
        font-weight: 700;
        padding: 2px 8px;
        border-radius: 9999px;
        background: rgba(245, 158, 11, 0.15);
        color: #fbbf24;
        border: 1px solid rgba(245, 158, 11, 0.3);
        margin-top: 6px;
    }

    /* Section Cards */
    .section-card {
        background: rgba(17, 24, 39, 0.75);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 24px;
        backdrop-filter: blur(12px);
    }

    .section-title {
        font-size: 1.25rem;
        font-weight: 700;
        color: #f1f5f9;
        margin-bottom: 16px;
        display: flex;
        align-items: center;
        gap: 10px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.06);
        padding-bottom: 10px;
    }

    /* Insight Banner */
    .insight-box {
        background: linear-gradient(135deg, rgba(30, 58, 138, 0.25) 0%, rgba(15, 23, 42, 0.6) 100%);
        border-left: 4px solid #3b82f6;
        border-radius: 0 12px 12px 0;
        padding: 14px 18px;
        margin: 14px 0 20px 0;
        color: #cbd5e1;
        font-size: 0.9rem;
        line-height: 1.5;
    }
    
    .insight-box strong {
        color: #93c5fd;
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #0b1120;
        border-right: 1px solid rgba(255, 255, 255, 0.06);
    }

    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: rgba(15, 23, 42, 0.6);
        padding: 6px;
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        color: #94a3b8;
        font-weight: 600;
        font-size: 0.88rem;
        padding: 8px 16px;
        border: none !important;
        background: transparent;
    }

    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%) !important;
        color: #ffffff !important;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.35);
    }

    /* Dataframe table styling */
    div[data-testid="stDataFrame"] {
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid rgba(255, 255, 255, 0.08);
    }

    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 6px;
        height: 6px;
    }
    ::-webkit-scrollbar-track {
        background: #0b1120;
    }
    ::-webkit-scrollbar-thumb {
        background: #1e293b;
        border-radius: 3px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #334155;
    }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)

def get_plotly_layout(title="", height=420):
    """Returns a unified sports analytics dark theme layout for Plotly figures."""
    layout = dict(
        title=dict(
            text=f"<b>{title}</b>" if title else "",
            font=dict(family="Outfit, sans-serif", size=15, color="#f1f5f9"),
            x=0.01,
            y=0.96
        ),
        paper_bgcolor="rgba(15, 23, 42, 0.75)",
        plot_bgcolor="rgba(11, 17, 32, 0.6)",
        font=dict(family="Outfit, sans-serif", color="#94a3b8", size=11),
        height=height,
        margin=dict(l=45, r=25, t=50, b=45),
        hoverlabel=dict(
            bgcolor="#1e293b",
            font_size=12,
            font_family="Outfit, sans-serif",
            font_color="#f8fafc",
            bordercolor="rgba(255, 255, 255, 0.15)"
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(size=11, color="#cbd5e1"),
            bgcolor="rgba(0,0,0,0)"
        ),
        xaxis=dict(
            gridcolor="rgba(255, 255, 255, 0.06)",
            zerolinecolor="rgba(255, 255, 255, 0.1)",
            tickfont=dict(size=10, color="#94a3b8"),
            title=dict(font=dict(size=11, color="#cbd5e1"))
        ),
        yaxis=dict(
            gridcolor="rgba(255, 255, 255, 0.06)",
            zerolinecolor="rgba(255, 255, 255, 0.1)",
            tickfont=dict(size=10, color="#94a3b8"),
            title=dict(font=dict(size=11, color="#cbd5e1"))
        )
    )
    return layout
