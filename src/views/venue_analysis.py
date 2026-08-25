import streamlit as st
import plotly.express as px
import pandas as pd
from src.metrics import get_venue_analysis_metrics
from src.components.charts import plot_venue_analysis
from src.components.kpi_cards import render_kpi_row, render_insight_banner

def render_venue_analysis_view(df_matches, df_deliveries):
    st.markdown("### 🏟️ Venue & Stadium Pitch Analytics")
    st.markdown("Evaluate ground dimensions, average scoring patterns, batting-first vs chasing biases, and team stadium strongholds.")
    
    if len(df_matches) == 0:
        st.warning("No match records found.")
        return
        
    df_venues = get_venue_analysis_metrics(df_matches, df_deliveries)
    
    if len(df_venues) == 0:
        st.warning("No venue metrics available.")
        return
        
    # Venue overview KPIs
    total_stadiums = len(df_venues)
    busiest_venue = df_venues.iloc[0]["venue"] if len(df_venues) > 0 else "N/A"
    busiest_matches = df_venues.iloc[0]["matches_played"] if len(df_venues) > 0 else 0
    
    if len(df_venues) > 0 and "avg_1st_innings_score" in df_venues.columns:
        highest_avg_1st_row = df_venues.sort_values(by="avg_1st_innings_score", ascending=False).iloc[0]
        high_score_ground = highest_avg_1st_row["venue"]
        high_score_avg = highest_avg_1st_row["avg_1st_innings_score"]
    else:
        high_score_ground, high_score_avg = "N/A", 0
    
    chase_mean = round(df_venues["chasing_win_pct"].mean(), 1) if "chasing_win_pct" in df_venues.columns and len(df_venues) > 0 else 0
    
    kpis = [
        {"title": "Total Stadiums", "value": f"{total_stadiums}", "subtitle": "Host venues", "icon": "🏟️"},
        {"title": "Most Active Venue", "value": f"{busiest_matches} matches", "badge": str(busiest_venue)[:22] + "...", "icon": "📍"},
        {"title": "Highest 1st Innings Avg", "value": f"{high_score_avg}", "badge": str(high_score_ground)[:22] + "...", "icon": "🔥"},
        {"title": "Chasing Friendly", "value": f"{chase_mean}%", "subtitle": "Avg chasing win rate", "icon": "🎯"}
    ]
    render_kpi_row(kpis)
    
    render_insight_banner(
        "Stadium Ground Dynamics",
        f"<b>{busiest_venue}</b> is the most frequented venue hosting {busiest_matches} fixtures. Grounds exhibit substantial pitch variation: <b>{high_score_ground}</b> tops 1st innings scoring at {high_score_avg} runs, while chasing bias heavily dominates grounds with evening dew factors."
    )
    
    # Visual: Bat 1st vs Chasing by Venue
    st.plotly_chart(plot_venue_analysis(df_venues, top_n=15), use_container_width=True)
    
    st.markdown("---")
    
    # Detailed Venue Matrix Table
    st.markdown("#### 📋 Comprehensive Venue Intelligence Table")
    
    # Find most successful team per venue
    venue_best_team = {}
    for venue, group in df_matches.groupby("venue"):
        win_counts = group["winner"].value_counts()
        if len(win_counts) > 0:
            top_t = win_counts.index[0]
            top_w = win_counts.iloc[0]
            venue_best_team[venue] = f"{top_t} ({top_w}W)"
        else:
            venue_best_team[venue] = "N/A"
            
    df_table = df_venues.copy()
    df_table["Most Dominant Team"] = df_table["venue"].map(venue_best_team)
    
    col_order = [
        "venue", "matches_played", "avg_1st_innings_score", "avg_2nd_innings_score", 
        "highest_score", "bat_first_win_pct", "chasing_win_pct", "Most Dominant Team"
    ]
    col_order = [c for c in col_order if c in df_table.columns]
    
    df_table_clean = df_table[col_order].rename(columns={
        "venue": "Venue / Stadium",
        "matches_played": "Matches",
        "avg_1st_innings_score": "Avg 1st Inn",
        "avg_2nd_innings_score": "Avg 2nd Inn",
        "highest_score": "High Score",
        "bat_first_win_pct": "Bat 1st Win %",
        "chasing_win_pct": "Chasing Win %"
    })
    
    st.dataframe(
        df_table_clean.style.background_gradient(subset=["Matches", "Avg 1st Inn", "Chasing Win %"], cmap="Blues"),
        use_container_width=True
    )
