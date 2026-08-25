import streamlit as st
from src.metrics import (
    compute_overview_kpis,
    get_matches_by_season,
    get_wins_by_team,
    get_runs_and_wickets_by_season
)
from src.components.kpi_cards import render_kpi_row, render_insight_banner
from src.components.charts import (
    plot_matches_by_season,
    plot_wins_by_team,
    plot_runs_and_wickets_trend
)

def render_overview_view(df_matches, df_deliveries):
    st.markdown("### 📊 Tournament High-Level Overview")
    st.markdown("A macro-level snapshot of tournament milestones, total matches, scoring evolution, and franchise standings.")
    
    if len(df_matches) == 0:
        st.warning("⚠️ No match records found for the selected filter combination.")
        return

    # Compute KPIs
    kpi = compute_overview_kpis(df_matches, df_deliveries)
    
    # Render KPI Cards in 2 Rows
    kpi_row_1 = [
        {"title": "Total Matches", "value": f"{kpi['total_matches']:,}", "subtitle": "Contested games", "icon": "🏟️"},
        {"title": "Total Seasons", "value": f"{kpi['total_seasons']}", "subtitle": "IPL editions", "icon": "📅"},
        {"title": "Total Teams", "value": f"{kpi['total_teams']}", "subtitle": "Franchises", "icon": "🛡️"},
        {"title": "Total Players", "value": f"{kpi['total_players']:,}", "subtitle": "Batsmen & Bowlers", "icon": "👥"}
    ]
    render_kpi_row(kpi_row_1)
    
    st.markdown("<div style='margin-top: 12px;'></div>", unsafe_allow_html=True)
    
    kpi_row_2 = [
        {"title": "Total Runs", "value": f"{kpi['total_runs']:,}", "subtitle": "Aggregate tournament runs", "icon": "🏏"},
        {"title": "Total Wickets", "value": f"{kpi['total_wickets']:,}", "subtitle": "Dismissals recorded", "icon": "🎯"},
        {"title": "Highest Team Total", "value": f"{kpi['highest_team_score']}", "badge": kpi['highest_scoring_team'], "icon": "🚀"},
        {"title": "Most Match Wins", "value": f"{kpi['most_successful_wins']}", "badge": kpi['most_successful_team'], "icon": "👑"}
    ]
    render_kpi_row(kpi_row_2)
    
    render_insight_banner(
        "Macro Trend",
        f"Across {kpi['total_matches']} matches and {kpi['total_seasons']} seasons, teams have scored a staggering {kpi['total_runs']:,} runs with {kpi['total_wickets']:,} wickets falling. <b>{kpi['most_successful_team']}</b> leads the historical tally with {kpi['most_successful_wins']} victories."
    )
    
    # Visualizations
    col1, col2 = st.columns(2)
    
    with col1:
        df_season_m = get_matches_by_season(df_matches)
        st.plotly_chart(plot_matches_by_season(df_season_m), use_container_width=True)
        
    with col2:
        df_wins = get_wins_by_team(df_matches)
        st.plotly_chart(plot_wins_by_team(df_wins), use_container_width=True)
        
    st.markdown("---")
    
    # Runs & Wickets Trend Chart
    df_runs_wickets = get_runs_and_wickets_by_season(df_deliveries)
    st.plotly_chart(plot_runs_and_wickets_trend(df_runs_wickets), use_container_width=True)
