import streamlit as st

def render_kpi_card(title, value, subtitle=None, badge=None, icon="🏏", col=None):
    """Renders a modern glassmorphic KPI card with title, large metric, subtitle and badge."""
    badge_html = f'<div class="kpi-badge">{badge}</div>' if badge else ''
    sub_html = f'<div class="kpi-subtitle">{subtitle}</div>' if subtitle else ''
    
    html = f"""
    <div class="kpi-card">
        <div class="kpi-title">
            <span>{icon}</span> {title}
        </div>
        <div class="kpi-value">{value}</div>
        {sub_html}
        {badge_html}
    </div>
    """
    if col is not None:
        col.markdown(html, unsafe_allow_html=True)
    else:
        st.markdown(html, unsafe_allow_html=True)

def render_kpi_row(cards_data):
    """
    Renders a row of KPI cards across responsive columns.
    cards_data: list of dicts with keys: title, value, subtitle, badge, icon
    """
    cols = st.columns(len(cards_data))
    for col, card in zip(cols, cards_data):
        render_kpi_card(
            title=card.get("title", ""),
            value=card.get("value", ""),
            subtitle=card.get("subtitle", None),
            badge=card.get("badge", None),
            icon=card.get("icon", "🏏"),
            col=col
        )

def render_insight_banner(title, text, icon="💡"):
    """Renders an analytical insights callout box."""
    html = f"""
    <div class="insight-box">
        <strong>{icon} {title}:</strong> {text}
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)
