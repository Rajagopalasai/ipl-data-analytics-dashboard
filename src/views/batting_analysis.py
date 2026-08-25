import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from src.metrics import get_batting_leaderboards
from src.components.charts import plot_strike_rate_vs_runs, plot_boundary_distribution
from src.theme import get_plotly_layout, get_team_color
from src.components.kpi_cards import render_insight_banner

def render_batting_analysis_view(df_deliveries):
    st.markdown("### 🏏 Advanced Batting Analytics")
    st.markdown("Detailed breakdown of scoring power, boundary distributions, strike rate efficiency, and individual batting records.")
    
    if len(df_deliveries) == 0:
        st.warning("No delivery data available.")
        return
        
    bat_data = get_batting_leaderboards(df_deliveries, min_balls=50)
    
    # Overview metrics
    total_runs = int(df_deliveries["runs_off_bat"].sum())
    total_4s = int((df_deliveries["runs_off_bat"] == 4).sum())
    total_6s = int((df_deliveries["runs_off_bat"] == 6).sum())
    boundary_runs = (total_4s * 4) + (total_6s * 6)
    boundary_pct = round((boundary_runs / total_runs) * 100, 1) if total_runs > 0 else 0
    
    render_insight_banner(
        "Batting Dynamics",
        f"A total of <b>{total_runs:,} off-bat runs</b> have been scored across the filtered dataset, including <b>{total_4s:,} fours</b> and <b>{total_6s:,} sixes</b>. Boundaries account for <b>{boundary_pct}%</b> of all runs scored off the bat."
    )
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Runs by Team
        team_runs = df_deliveries.groupby("batting_team")["runs_off_bat"].sum().reset_index()
        team_runs = team_runs.sort_values(by="runs_off_bat", ascending=True)
        colors = [get_team_color(t) for t in team_runs["batting_team"]]
        
        fig_team_runs = go.Figure(go.Bar(
            y=team_runs["batting_team"],
            x=team_runs["runs_off_bat"],
            orientation="h",
            marker=dict(color=colors, line=dict(color="rgba(255,255,255,0.2)", width=1)),
            hovertemplate="<b>%{y}</b><br>Runs: %{x:,}<extra></extra>"
        ))
        layout = get_plotly_layout("Total Runs Scored by Franchise", height=400)
        layout["xaxis"]["title"] = "Total Batting Runs"
        fig_team_runs.update_layout(layout)
        st.plotly_chart(fig_team_runs, use_container_width=True)
        
    with col2:
        # Boundary Distribution Donut Chart
        st.plotly_chart(plot_boundary_distribution(df_deliveries), use_container_width=True)
        
    st.markdown("---")
    
    # Strike Rate vs Runs Scatter Analysis
    st.markdown("#### ⚡ Strike Rate vs Runs Volume (Batsmen Quadrant)")
    col_filter, _ = st.columns([1, 2])
    with col_filter:
        min_balls_filter = st.slider("Minimum Legal Balls Faced Filter:", min_value=50, max_value=1000, value=150, step=50)
        
    st.plotly_chart(plot_strike_rate_vs_runs(bat_data["all"], min_balls=min_balls_filter), use_container_width=True)
    
    st.markdown("---")
    
    # Highest Individual Scores
    st.markdown("#### 🚀 Highest Individual Innings Scores")
    match_batting = df_deliveries.groupby(["match_id", "season", "batting_team", "bowling_team", "striker"]).agg(
        runs=("runs_off_bat", "sum"),
        balls=("is_legal_ball", "sum"),
        fours=("is_four", "sum"),
        sixes=("is_six", "sum")
    ).reset_index()
    match_batting["strike_rate"] = ((match_batting["runs"] / match_batting["balls"]) * 100).round(1)
    top_innings = match_batting.sort_values(by="runs", ascending=False).head(15)
    
    top_innings.columns = ["Match ID", "Season", "Team", "Against", "Batsman", "Runs", "Balls", "4s", "6s", "SR"]
    st.dataframe(
        top_innings[["Batsman", "Runs", "Balls", "4s", "6s", "SR", "Team", "Against", "Season"]].style.background_gradient(subset=["Runs"], cmap="YlOrRd"),
        use_container_width=True
    )
