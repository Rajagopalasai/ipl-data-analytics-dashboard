import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from src.theme import get_plotly_layout, get_team_color, TEAM_COLORS
from src.components.kpi_cards import render_kpi_row, render_insight_banner

def render_advanced_insights_view(df_matches, df_deliveries):
    st.markdown("### 🧠 Advanced Analytical Insights & Strategic Deep-Dives")
    st.markdown("In-depth analytical answers to core tactical hypotheses in IPL cricket history.")
    
    if len(df_matches) == 0 or len(df_deliveries) == 0:
        st.warning("⚠️ Insufficient data available for advanced analytics under current filters.")
        return
        
    insight_tab1, insight_tab2, insight_tab3, insight_tab4 = st.tabs([
        "🪙 Toss & Chasing Dynamics",
        "📈 Scoring Evolution & Phase Rates",
        "🎯 Batsman Consistency Index",
        "👑 Franchise Dynasties & Dominance"
    ])
    
    # TAB 1: Toss & Chasing Dynamics
    with insight_tab1:
        st.markdown("#### 1. Toss Impact & Chasing Advantage Analysis")
        
        # Calculate Chasing vs Defending over time
        valid_matches = df_matches[df_matches["result_type"].isin(["Runs", "Wickets"])].copy()
        
        if len(valid_matches) > 0:
            chase_by_season = valid_matches.groupby("season").agg(
                total=("match_id", "count"),
                chasing_wins=("result_type", lambda x: (x == "Wickets").sum()),
                defending_wins=("result_type", lambda x: (x == "Runs").sum()),
                toss_wins_match=("toss_match_winner", "sum")
            ).reset_index()
            
            chase_by_season["chasing_win_pct"] = ((chase_by_season["chasing_wins"] / chase_by_season["total"]) * 100).round(1)
            chase_by_season["defending_win_pct"] = ((chase_by_season["defending_wins"] / chase_by_season["total"]) * 100).round(1)
            chase_by_season["toss_win_pct"] = ((chase_by_season["toss_wins_match"] / chase_by_season["total"]) * 100).round(1)
            
            fig_chase = go.Figure()
            fig_chase.add_trace(go.Scatter(
                x=chase_by_season["season"].astype(str),
                y=chase_by_season["chasing_win_pct"],
                name="Chasing (Batting 2nd) Win %",
                mode="lines+markers",
                line=dict(color="#3B82F6", width=3),
                marker=dict(size=8)
            ))
            fig_chase.add_trace(go.Scatter(
                x=chase_by_season["season"].astype(str),
                y=chase_by_season["defending_win_pct"],
                name="Defending (Batting 1st) Win %",
                mode="lines+markers",
                line=dict(color="#F59E0B", width=3),
                marker=dict(size=8)
            ))
            fig_chase.add_hline(y=50, line_dash="dash", line_color="rgba(255,255,255,0.3)", annotation_text="50% Equilibrium")
            
            layout_chase = get_plotly_layout("Batting First vs Chasing Win Rate Evolution", height=380)
            layout_chase["xaxis"]["title"] = "Season"
            layout_chase["yaxis"]["title"] = "Win Percentage (%)"
            layout_chase["yaxis"]["range"] = [0, 100]
            fig_chase.update_layout(layout_chase)
            st.plotly_chart(fig_chase, use_container_width=True)
        else:
            st.info("No completed run/wicket match records for chasing trend chart.")
            
        # Best Chasing Teams
        st.markdown("#### 🏃 Franchise Records in Run Chases (Batting 2nd)")
        team_chase_stats = []
        teams_in_scope = set(df_matches["team1"].dropna()).union(set(df_matches["team2"].dropna()))
        
        for team in sorted(list(teams_in_scope)):
            chased_m = df_matches[
                ((df_matches["toss_winner"] == team) & (df_matches["toss_decision"] == "field")) |
                ((df_matches["toss_winner"] != team) & (df_matches["toss_decision"] == "bat") & ((df_matches["team1"] == team) | (df_matches["team2"] == team)))
            ]
            chase_count = len(chased_m)
            if chase_count > 0:
                wins_chasing = (chased_m["winner"] == team).sum()
                chase_win_pct = round((wins_chasing / chase_count) * 100, 1)
                team_chase_stats.append({
                    "Franchise": team,
                    "Total Chases": chase_count,
                    "Successful Chases": wins_chasing,
                    "Chasing Win %": chase_win_pct
                })
                
        if team_chase_stats:
            df_team_chase = pd.DataFrame(team_chase_stats).sort_values("Chasing Win %", ascending=False)
            st.dataframe(
                df_team_chase.style.background_gradient(subset=["Chasing Win %"], cmap="Blues"),
                use_container_width=True
            )
        else:
            st.info("No chasing data available for the active filter combination.")

    # TAB 2: Scoring Evolution & Phase Rates
    with insight_tab2:
        st.markdown("#### 2. Tournament Run Rate & Phase Progression")
        
        if len(df_deliveries) > 0 and "phase" in df_deliveries.columns:
            season_phase_runs = df_deliveries.groupby(["season", "phase"]).agg(
                runs=("total_runs", "sum"),
                balls=("is_legal_ball", "sum")
            ).reset_index()
            season_phase_runs["run_rate"] = ((season_phase_runs["runs"] / (season_phase_runs["balls"].replace(0, np.nan) / 6))).round(2).fillna(0)
            
            fig_phase = px.line(
                season_phase_runs,
                x=season_phase_runs["season"].astype(str),
                y="run_rate",
                color="phase",
                markers=True,
                color_discrete_map={
                    "Powerplay (1-6)": "#3B82F6",
                    "Middle Overs (7-15)": "#10B981",
                    "Death Overs (16-20)": "#EF4444"
                },
                labels={"run_rate": "Run Rate (Runs/Over)", "season": "Season", "phase": "Match Phase"}
            )
            layout_phase = get_plotly_layout("Scoring Evolution by Match Phase (Powerplay, Middle, Death)", height=400)
            fig_phase.update_layout(layout_phase)
            st.plotly_chart(fig_phase, use_container_width=True)
            
            render_insight_banner(
                "Phase Scoring Insights",
                "Scoring in modern IPL has accelerated radically, particularly in the <b>Powerplay</b> (averaging over 8.8+ RPO in recent seasons) and <b>Death Overs</b> (exceeding 11.5+ RPO). Impact player rules and batting aggression have pushed run rates to all-time highs."
            )
        else:
            st.info("No delivery phase records available.")

    # TAB 3: Batsman Consistency Index
    with insight_tab3:
        st.markdown("#### 3. Batsman Consistency & Reliability Index")
        st.markdown("Measures not just aggregate volume, but innings consistency (30+ score frequency and scoring reliability).")
        
        batsman_inns = df_deliveries.groupby(["striker", "match_id"])["runs_off_bat"].sum().reset_index()
        
        consistency_records = []
        for player, group in batsman_inns.groupby("striker"):
            innings_count = len(group)
            if innings_count >= 1:
                mean_runs = group["runs_off_bat"].mean()
                thirty_plus = (group["runs_off_bat"] >= 30).sum()
                fifty_plus = (group["runs_off_bat"] >= 50).sum()
                thirty_pct = round((thirty_plus / innings_count) * 100, 1)
                
                # Consistency Score = (Mean * 0.6) + (30+ % * 0.4)
                cons_index = round((mean_runs * 0.6) + (thirty_pct * 0.4), 2)
                
                consistency_records.append({
                    "Batsman": player,
                    "Innings": innings_count,
                    "Avg Runs / Inning": round(mean_runs, 1),
                    "30+ Scores": thirty_plus,
                    "30+ Conversion %": thirty_pct,
                    "50+ Scores": fifty_plus,
                    "Consistency Index": cons_index
                })
                
        if consistency_records:
            df_cons = pd.DataFrame(consistency_records).sort_values("Consistency Index", ascending=False).head(20)
            
            col_c1, col_c2 = st.columns([3, 2])
            with col_c1:
                top_cons_plot = df_cons.head(12)
                fig_cons = go.Figure(go.Bar(
                    x=top_cons_plot["Consistency Index"],
                    y=top_cons_plot["Batsman"],
                    orientation="h",
                    marker=dict(color=top_cons_plot["Consistency Index"], colorscale="Viridis"),
                    hovertemplate="<b>%{y}</b><br>Consistency Score: %{x}<extra></extra>"
                ))
                layout_c = get_plotly_layout("Top Consistent Batsmen in Filter Selection", height=420)
                layout_c["yaxis"]["autorange"] = "reversed"
                layout_c["xaxis"]["title"] = "Consistency Score Index"
                fig_cons.update_layout(layout_c)
                st.plotly_chart(fig_cons, use_container_width=True)
                
            with col_c2:
                st.markdown("**Top Consistency Rankings Table**")
                st.dataframe(
                    df_cons[["Batsman", "Innings", "Avg Runs / Inning", "30+ Conversion %", "Consistency Index"]].style.background_gradient(subset=["Consistency Index"], cmap="Greens"),
                    use_container_width=True,
                    height=420
                )
        else:
            st.info("No batsman innings data available for consistency index.")

    # TAB 4: Franchise Dynasties & Dominance
    with insight_tab4:
        st.markdown("#### 4. Franchise Dynasties & Era Dominance")
        
        def get_era(season):
            if season <= 2011:
                return "Inaugural Era (2008–2011)"
            elif season <= 2015:
                return "Middle Era (2012–2015)"
            elif season <= 2020:
                return "Expansion Era (2016–2020)"
            else:
                return "Modern 10-Team Era (2021–2026)"
                
        df_matches_era = df_matches.copy()
        df_matches_era["era"] = df_matches_era["season"].apply(get_era)
        
        era_records = []
        for (era, team), group in df_matches_era.groupby(["era", "winner"]):
            if not team or team == "None" or str(team).strip() == "":
                continue
            era_records.append({
                "Era": era,
                "Franchise": team,
                "Wins": len(group)
            })
            
        if era_records:
            df_era = pd.DataFrame(era_records)
            top_teams_era = df_era.groupby("Franchise")["Wins"].sum().sort_values(ascending=False).head(8).index.tolist()
            df_era_top = df_era[df_era["Franchise"].isin(top_teams_era)]
            
            fig_era = px.bar(
                df_era_top,
                x="Era",
                y="Wins",
                color="Franchise",
                barmode="group",
                color_discrete_map=TEAM_COLORS,
                category_orders={"Era": [
                    "Inaugural Era (2008–2011)",
                    "Middle Era (2012–2015)",
                    "Expansion Era (2016–2020)",
                    "Modern 10-Team Era (2021–2026)"
                ]}
            )
            layout_era = get_plotly_layout("Franchise Wins Across IPL Eras", height=420)
            fig_era.update_layout(layout_era)
            st.plotly_chart(fig_era, use_container_width=True)
            
            render_insight_banner(
                "Dynasty Breakdown",
                "<b>Chennai Super Kings (CSK)</b> and <b>Mumbai Indians (MI)</b> established sustained multi-era dominance with consistent playoff qualifications across 15+ years. <b>Kolkata Knight Riders (KKR)</b> peaked in the 2012–2014 & 2024 cycles, while newer franchises (GT, LSG) made immediate impacts in the 10-team era."
            )
        else:
            st.info("No match winner data available for era dominance chart.")
