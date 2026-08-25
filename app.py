import streamlit as st
import pandas as pd
import numpy as np

# Page configuration
st.set_page_config(
    page_title="IPL Data Analytics Hub | Interactive Portfolio Dashboard",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded"
)

from src.theme import apply_custom_css
from src.data_loader import load_raw_data, get_filter_options, filter_dataset
from src.components.filters import render_sidebar_filters

# Import View Modules
from src.views.overview import render_overview_view
from src.views.team_analysis import render_team_analysis_view
from src.views.team_comparison import render_team_comparison_view
from src.views.player_analysis import render_player_analysis_view
from src.views.batting_analysis import render_batting_analysis_view
from src.views.bowling_analysis import render_bowling_analysis_view
from src.views.toss_analysis import render_toss_analysis_view
from src.views.venue_analysis import render_venue_analysis_view
from src.views.advanced_insights import render_advanced_insights_view

def main():
    # Inject styling
    apply_custom_css()
    
    # Load canonical datasets
    try:
        df_matches, df_deliveries = load_raw_data()
    except Exception as e:
        st.error(f"Error loading datasets: {e}")
        st.info("Ensure you have run `python scripts/process_data.py` to compile the dataset files.")
        return

    # Extract filter metadata
    filter_opts = get_filter_options(df_matches, df_deliveries)
    
    # Render Sidebar Filters
    active_filters = render_sidebar_filters(filter_opts)
    
    # Filter datasets dynamically
    m_filtered, d_filtered = filter_dataset(
        df_matches=df_matches,
        df_deliveries=df_deliveries,
        selected_seasons=active_filters["seasons"],
        selected_team=active_filters["team"],
        selected_venue=active_filters["venue"],
        selected_toss_dec=active_filters["toss_decision"],
        selected_result=active_filters["match_result"]
    )
    
    # Main Header
    st.markdown("""
    <div class="main-header">
        <div>
            <h1>🏏 IPL Cricket Analytics Hub</h1>
            <p>Interactive Data Intelligence, Franchise Diagnostics, Player Metrics & Tactical Insights (2008–2026)</p>
        </div>
        <div style="text-align: right;">
            <span style="background: rgba(59, 130, 246, 0.2); color: #60a5fa; padding: 4px 12px; border-radius: 9999px; font-weight: 600; font-size: 0.8rem; border: 1px solid rgba(59, 130, 246, 0.4);">
                ● Live Portfolio Analytics
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Active Filter Status Badge Row
    active_badges = []
    if len(active_filters["seasons"]) < len(filter_opts["seasons"]):
        active_badges.append(f"Seasons: {len(active_filters['seasons'])} selected")
    if active_filters["team"] != "All":
        active_badges.append(f"Team: {active_filters['team']}")
    if active_filters["venue"] != "All":
        active_badges.append(f"Venue: {active_filters['venue']}")
    if active_filters["toss_decision"] != "All":
        active_badges.append(f"Toss: {active_filters['toss_decision'].capitalize()}")
    if active_filters["match_result"] != "All":
        active_badges.append(f"Result: {active_filters['match_result']}")
        
    if active_badges:
        badge_text = " | ".join(active_badges)
        st.markdown(f"<div style='margin-bottom: 16px; font-size: 0.85rem; color: #fbbf24;'>⚡ <b>Filtered View:</b> {badge_text} ({len(m_filtered)} matches matching)</div>", unsafe_allow_html=True)

    # 9 Interactive Sections
    tab_overview, tab_team, tab_comp, tab_player, tab_bat, tab_bowl, tab_toss, tab_venue, tab_insights = st.tabs([
        "📊 Overview",
        "🛡️ Team Analysis",
        "⚔️ Team Comparison",
        "👤 Player Analysis",
        "🏏 Batting Analysis",
        "🎯 Bowling Analysis",
        "🪙 Toss Analysis",
        "🏟️ Venue Analysis",
        "🧠 Advanced Insights"
    ])
    
    # Pass available teams
    teams_available = sorted(list(set(m_filtered["team1"].dropna()).union(set(m_filtered["team2"].dropna()))))
    if not teams_available:
        teams_available = filter_opts["teams"]

    with tab_overview:
        render_overview_view(m_filtered, d_filtered)
        
    with tab_team:
        render_team_analysis_view(m_filtered, d_filtered, teams_available)
        
    with tab_comp:
        render_team_comparison_view(m_filtered, d_filtered, teams_available)
        
    with tab_player:
        # Pass available players
        batsmen = d_filtered["striker"].dropna().unique()
        bowlers = d_filtered["bowler"].dropna().unique()
        players_available = sorted(list(set(batsmen).union(set(bowlers))))
        if not players_available:
            players_available = filter_opts["players"]
        render_player_analysis_view(d_filtered, players_available)
        
    with tab_bat:
        render_batting_analysis_view(d_filtered)
        
    with tab_bowl:
        render_bowling_analysis_view(d_filtered)
        
    with tab_toss:
        render_toss_analysis_view(m_filtered)
        
    with tab_venue:
        render_venue_analysis_view(m_filtered, d_filtered)
        
    with tab_insights:
        render_advanced_insights_view(m_filtered, d_filtered)

    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="display: flex; justify-content: space-between; align-items: center; padding: 12px 0; font-size: 0.82rem; color: #64748b;">
        <div>
            <b>IPL Analytics Hub</b> — Engineered with Streamlit, Plotly & Pandas
        </div>
        <div>
            Data Source: Cricsheet Ball-by-Ball Match Registry | 100% Calculated Statistics
        </div>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
