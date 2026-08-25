import streamlit as st
import plotly.graph_objects as go
from src.metrics import get_toss_analysis_metrics
from src.components.kpi_cards import render_kpi_row, render_insight_banner
from src.components.charts import plot_toss_decision_donut, plot_toss_by_season

def render_toss_analysis_view(df_matches):
    st.markdown("### 🪙 Toss Decisions & Match Outcome Correlation")
    st.markdown("Quantify whether winning the coin toss influences match outcomes, and examine shifting captain strategies over time.")
    
    if len(df_matches) == 0:
        st.warning("No match data available.")
        return
        
    toss_data = get_toss_analysis_metrics(df_matches)
    
    # KPI Row
    kpis = [
        {"title": "Total Tosses", "value": f"{toss_data['total_matches']:,}", "subtitle": "Coin flips recorded", "icon": "🪙"},
        {"title": "Toss & Match Won", "value": f"{toss_data['toss_match_wins']:,}", "subtitle": f"{toss_data['toss_match_win_pct']}% conversion", "icon": "🏆"},
        {"title": "Elected to Field", "value": f"{toss_data['toss_field_count']:,}", "badge": f"{toss_data['toss_field_win_pct']}% Win Rate", "icon": "🏃"},
        {"title": "Elected to Bat", "value": f"{toss_data['toss_bat_count']:,}", "badge": f"{toss_data['toss_bat_win_pct']}% Win Rate", "icon": "🏏"}
    ]
    render_kpi_row(kpis)
    
    # Analytical Insight Banner
    diff = abs(toss_data['toss_match_win_pct'] - 50.0)
    advantage_text = (
        f"Winning the toss gives a slight edge with a <b>{toss_data['toss_match_win_pct']}% match win rate</b> (+{diff:.1f}% over 50/50 baseline). "
        f"Teams electing to <b>Field First</b> win {toss_data['toss_field_win_pct']}% of the time, compared to {toss_data['toss_bat_win_pct']}% when batting first."
    )
    render_insight_banner("Toss Advantage Finding", advantage_text)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.plotly_chart(plot_toss_decision_donut(toss_data), use_container_width=True)
        
    with col2:
        st.plotly_chart(plot_toss_by_season(toss_data["toss_by_season"]), use_container_width=True)
        
    st.markdown("---")
    
    # Team-by-Team Toss Strategy & Win Conversion Table
    st.markdown("#### 🛡️ Franchise-Wise Toss Strategy & Conversion Rate")
    
    team_toss_summary = []
    for team, group in df_matches.groupby("toss_winner"):
        if not team or team == "None":
            continue
        t_won = len(group)
        t_bat = (group["toss_decision"] == "bat").sum()
        t_field = (group["toss_decision"] == "field").sum()
        m_won_after_toss = (group["winner"] == team).sum()
        win_rate = round((m_won_after_toss / t_won) * 100, 1)
        team_toss_summary.append({
            "Franchise": team,
            "Tosses Won": t_won,
            "Chose Bat": t_bat,
            "Chose Field": t_field,
            "Matches Won Post-Toss": m_won_after_toss,
            "Toss-to-Match Win %": win_rate
        })
        
    import pandas as pd
    df_team_toss = pd.DataFrame(team_toss_summary).sort_values(by="Toss-to-Match Win %", ascending=False)
    st.dataframe(
        df_team_toss.style.background_gradient(subset=["Toss-to-Match Win %"], cmap="Blues"),
        use_container_width=True
    )
