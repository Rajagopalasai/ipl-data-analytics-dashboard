import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from src.metrics import get_bowling_leaderboards
from src.components.charts import plot_economy_vs_wickets
from src.theme import get_plotly_layout, get_team_color
from src.components.kpi_cards import render_insight_banner

def render_bowling_analysis_view(df_deliveries):
    st.markdown("### 🎯 Advanced Bowling Analytics")
    st.markdown("Assess bowling efficiency, dot ball mastery, strike rates, economy rates, and team bowling strength.")
    
    if len(df_deliveries) == 0:
        st.warning("No delivery records available.")
        return
        
    bowl_data = get_bowling_leaderboards(df_deliveries, min_balls=60)
    
    # Overview Bowling KPIs
    total_wickets = int(df_deliveries["is_bowler_wicket"].sum())
    total_dot_balls = int(df_deliveries["is_dot"].sum())
    total_balls = int(df_deliveries["is_legal_ball"].sum())
    overall_dot_pct = round((total_dot_balls / max(1, total_balls)) * 100, 1)
    overall_econ = round((df_deliveries["total_runs"].sum() / (max(1, total_balls) / 6)), 2)
    
    render_insight_banner(
        "Bowling Dynamics",
        f"A total of <b>{total_wickets:,} bowler dismissals</b> have occurred. Bowlers delivered <b>{total_dot_balls:,} dot balls</b> ({overall_dot_pct}% of all balls), maintaining a tournament aggregate economy of <b>{overall_econ} RPO</b>."
    )
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Wickets by Team
        team_wickets = df_deliveries.groupby("bowling_team")["is_bowler_wicket"].sum().reset_index()
        team_wickets = team_wickets.sort_values(by="is_bowler_wicket", ascending=True)
        colors = [get_team_color(t) for t in team_wickets["bowling_team"]]
        
        fig_team_w = go.Figure(go.Bar(
            y=team_wickets["bowling_team"],
            x=team_wickets["is_bowler_wicket"],
            orientation="h",
            marker=dict(color=colors, line=dict(color="rgba(255,255,255,0.2)", width=1)),
            hovertemplate="<b>%{y}</b><br>Wickets: %{x:,}<extra></extra>"
        ))
        layout = get_plotly_layout("Total Wickets Taken by Franchise", height=400)
        layout["xaxis"]["title"] = "Total Wickets"
        fig_team_w.update_layout(layout)
        st.plotly_chart(fig_team_w, use_container_width=True)
        
    with col2:
        # Dot Ball % Leaders Bar Chart
        top_dots = bowl_data["best_dot_pct"].head(10).sort_values("dot_pct", ascending=True)
        fig_dots = go.Figure(go.Bar(
            y=top_dots["bowler"],
            x=top_dots["dot_pct"],
            orientation="h",
            marker=dict(color="#06B6D4", line=dict(color="rgba(255,255,255,0.2)", width=1)),
            text=[f"{v}%" for v in top_dots["dot_pct"]],
            textposition="auto",
            hovertemplate="<b>%{y}</b><br>Dot Ball %: %{x}%<extra></extra>"
        ))
        layout_dots = get_plotly_layout("Top 10 Bowlers by Dot Ball Percentage", height=400)
        layout_dots["xaxis"]["title"] = "Dot Ball %"
        fig_dots.update_layout(layout_dots)
        st.plotly_chart(fig_dots, use_container_width=True)
        
    st.markdown("---")
    
    # Economy vs Wickets Scatter Quadrant
    st.markdown("#### 🛡️ Bowling Economy vs Wickets (Bowlers Quadrant)")
    col_filter, _ = st.columns([1, 2])
    with col_filter:
        min_balls_bowl = st.slider("Minimum Legal Balls Bowled Filter:", min_value=60, max_value=1200, value=180, step=60)
        
    st.plotly_chart(plot_economy_vs_wickets(bowl_data["all"], min_balls=min_balls_bowl), use_container_width=True)
    
    st.markdown("---")
    
    # Bowling Figure Records
    st.markdown("#### 🌟 Hall of Fame Bowling Figures")
    match_bowl = df_deliveries.groupby(["match_id", "season", "bowling_team", "batting_team", "bowler"]).agg(
        wickets=("is_bowler_wicket", "sum"),
        runs=("total_runs", "sum"),
        balls=("is_legal_ball", "sum"),
        dots=("is_dot", "sum")
    ).reset_index()
    match_bowl["overs"] = (match_bowl["balls"] / 6).round(1)
    match_bowl["economy"] = (match_bowl["runs"] / (match_bowl["balls"] / 6)).round(2)
    match_bowl["Figures"] = match_bowl["wickets"].astype(str) + "/" + match_bowl["runs"].astype(str)
    
    best_all_time = match_bowl.sort_values(by=["wickets", "runs"], ascending=[False, True]).head(15).copy()
    best_all_time = best_all_time.rename(columns={
        "bowler": "Bowler",
        "overs": "Overs",
        "runs": "Runs Conceded",
        "dots": "Dots",
        "economy": "Economy",
        "bowling_team": "Team",
        "batting_team": "Against",
        "season": "Season"
    })
    st.dataframe(
        best_all_time[["Bowler", "Figures", "Overs", "Runs Conceded", "Dots", "Economy", "Team", "Against", "Season"]].style.background_gradient(subset=["Runs Conceded"], cmap="Purples_r"),
        use_container_width=True
    )
