import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from src.metrics import get_player_profile, get_batting_leaderboards, get_bowling_leaderboards
from src.components.kpi_cards import render_kpi_row, render_insight_banner
from src.theme import get_plotly_layout

def render_player_analysis_view(df_deliveries, filter_players):
    st.markdown("### 👤 Player Diagnostics, Duels & Leaderboards")
    st.markdown("Analyze individual player metrics, compare star players head-to-head, and inspect all-time tournament leaderboards.")
    
    if len(df_deliveries) == 0:
        st.warning("No delivery records available.")
        return
        
    tab_single, tab_duel, tab_boards = st.tabs([
        "🏏 Individual Diagnostics",
        "⚔️ Player Head-to-Head Duel",
        "🏆 Tournament Leaderboards"
    ])
    
    # SUB-TAB 1: Single Player Profile
    with tab_single:
        popular_players = ["V Kohli", "MS Dhoni", "RG Sharma", "AB de Villiers", "DA Warner", "CH Gayle", "JJ Bumrah", "YS Chahal", "Rashid Khan", "SP Narine"]
        available_popular = [p for p in popular_players if p in filter_players]
        
        if available_popular:
            st.markdown("<div style='font-size: 0.82rem; color: #94a3b8; margin-bottom: 6px;'>⭐ <b>Quick Select Stars:</b></div>", unsafe_allow_html=True)
            pop_cols = st.columns(min(len(available_popular), 8))
            for idx, p_name in enumerate(available_popular[:8]):
                if pop_cols[idx].button(p_name, key=f"quick_p_{p_name}", use_container_width=True):
                    st.session_state["selected_player_name"] = p_name
                    st.rerun()

        # Player Search Selector
        col_sel, _ = st.columns([1, 2])
        with col_sel:
            current_p = st.session_state.get("selected_player_name", "V Kohli")
            if current_p not in filter_players:
                current_p = filter_players[0]
                
            selected_player = st.selectbox(
                "Search / Select Player:",
                options=filter_players,
                index=filter_players.index(current_p),
                key="single_player_select"
            )
            st.session_state["selected_player_name"] = selected_player
            
        profile = get_player_profile(df_deliveries, selected_player)
        
        if profile:
            st.markdown(f"#### 🏏 Player Profile: **{selected_player}**")
            
            # Batting KPIs
            bat_kpis = [
                {"title": "Total Runs", "value": f"{profile['total_runs']:,}", "subtitle": f"{profile['balls_faced']:,} balls faced", "icon": "🏏"},
                {"title": "Batting Average", "value": f"{profile['batting_avg']}", "subtitle": f"{profile['dismissals']} dismissals", "icon": "📊"},
                {"title": "Strike Rate", "value": f"{profile['strike_rate']}", "subtitle": "Runs per 100 balls", "icon": "⚡"},
                {"title": "Highest Score", "value": f"{profile['highest_score']}", "badge": f"{profile['hundreds']} 100s | {profile['fifties']} 50s", "icon": "🚀"}
            ]
            render_kpi_row(bat_kpis)
            
            st.markdown("<div style='margin-top: 12px;'></div>", unsafe_allow_html=True)
            
            # Bowling KPIs
            bowl_kpis = [
                {"title": "Wickets Taken", "value": f"{profile['wickets']}", "subtitle": f"{profile['overs_bowled']} overs bowled", "icon": "🎯"},
                {"title": "Economy Rate", "value": f"{profile['economy']}" if profile['overs_bowled'] > 0 else "N/A", "subtitle": "Runs per over", "icon": "🛡️"},
                {"title": "Best Bowling", "value": f"{profile['best_bowling']}", "subtitle": "Match figures", "icon": "🌟"},
                {"title": "Boundaries Hit", "value": f"{profile['fours']} 4s / {profile['sixes']} 6s", "badge": f"{profile['matches']} matches", "icon": "💥"}
            ]
            render_kpi_row(bowl_kpis)
            
            # Visuals: Season Form + Dismissal Modes
            col1, col2 = st.columns(2)
            
            with col1:
                if len(profile["season_batting"]) > 0:
                    fig = go.Figure()
                    fig.add_trace(go.Bar(
                        x=profile["season_batting"]["season"].astype(str),
                        y=profile["season_batting"]["runs"],
                        name="Runs",
                        marker=dict(color="#3B82F6"),
                        hovertemplate="<b>Season %{x}</b><br>Runs: %{y}<extra></extra>"
                    ))
                    fig.add_trace(go.Scatter(
                        x=profile["season_batting"]["season"].astype(str),
                        y=profile["season_batting"]["strike_rate"],
                        name="Strike Rate",
                        yaxis="y2",
                        mode="lines+markers",
                        line=dict(color="#F59E0B", width=2),
                        hovertemplate="<b>Season %{x}</b><br>SR: %{y}<extra></extra>"
                    ))
                    layout = get_plotly_layout(f"{selected_player} - Runs & Strike Rate by Season", height=350)
                    layout["xaxis"]["title"] = "Season"
                    layout["yaxis"]["title"] = "Runs"
                    layout["yaxis2"] = dict(
                        title=dict(text="Strike Rate", font=dict(size=11, color="#F59E0B")),
                        overlaying="y",
                        side="right",
                        gridcolor="rgba(0,0,0,0)",
                        tickfont=dict(size=10, color="#F59E0B")
                    )
                    fig.update_layout(layout)
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No season batting records for this player.")
                    
            with col2:
                if len(profile["dismissal_modes"]) > 0:
                    fig_d = go.Figure(data=[go.Pie(
                        labels=profile["dismissal_modes"]["wicket_type"].str.capitalize(),
                        values=profile["dismissal_modes"]["count"],
                        hole=0.55,
                        marker=dict(colors=px.colors.qualitative.Prism, line=dict(color="#0f172a", width=2)),
                        textinfo="percent+label",
                        hovertemplate="<b>%{label}</b>: %{value} times (%{percent})<extra></extra>"
                    )])
                    layout_d = get_plotly_layout(f"{selected_player} - Dismissal Types", height=350)
                    fig_d.update_layout(layout_d)
                    st.plotly_chart(fig_d, use_container_width=True)
                else:
                    st.info("No dismissal data available.")

    # SUB-TAB 2: Player Head-to-Head Duel
    with tab_duel:
        st.markdown("#### ⚔️ Player vs Player Comparison Analyzer")
        col_p1, col_p2 = st.columns(2)
        with col_p1:
            p1_default = "V Kohli" if "V Kohli" in filter_players else filter_players[0]
            player1 = st.selectbox("Select Player 1:", options=filter_players, index=filter_players.index(p1_default), key="duel_p1")
        with col_p2:
            p2_default = "RG Sharma" if "RG Sharma" in filter_players else (filter_players[1] if len(filter_players) > 1 else filter_players[0])
            player2 = st.selectbox("Select Player 2:", options=filter_players, index=filter_players.index(p2_default), key="duel_p2")
            
        prof1 = get_player_profile(df_deliveries, player1)
        prof2 = get_player_profile(df_deliveries, player2)
        
        if prof1 and prof2:
            metrics_compare = [
                {"Metric": "Matches Played", player1: prof1["matches"], player2: prof2["matches"]},
                {"Metric": "Total Runs", player1: prof1["total_runs"], player2: prof2["total_runs"]},
                {"Metric": "Batting Average", player1: prof1["batting_avg"], player2: prof2["batting_avg"]},
                {"Metric": "Batting Strike Rate", player1: prof1["strike_rate"], player2: prof2["strike_rate"]},
                {"Metric": "Highest Score", player1: prof1["highest_score"], player2: prof2["highest_score"]},
                {"Metric": "Centuries (100s)", player1: prof1["hundreds"], player2: prof2["hundreds"]},
                {"Metric": "Fifties (50s)", player1: prof1["fifties"], player2: prof2["fifties"]},
                {"Metric": "Fours (4s)", player1: prof1["fours"], player2: prof2["fours"]},
                {"Metric": "Sixes (6s)", player1: prof1["sixes"], player2: prof2["sixes"]},
                {"Metric": "Wickets Taken", player1: prof1["wickets"], player2: prof2["wickets"]},
                {"Metric": "Economy Rate", player1: prof1["economy"], player2: prof2["economy"]}
            ]
            df_compare = pd.DataFrame(metrics_compare)
            
            col_duel_table, col_duel_chart = st.columns([1, 1])
            with col_duel_table:
                st.markdown(f"**Side-by-Side Statistics Matrix**")
                st.dataframe(df_compare, use_container_width=True, height=420)
                
            with col_duel_chart:
                categories = ["Runs/100", "Bat Avg", "Strike Rate", "6s / 5", "4s / 10"]
                v1 = [prof1["total_runs"]/100, prof1["batting_avg"], prof1["strike_rate"], prof1["sixes"]/5, prof1["fours"]/10]
                v2 = [prof2["total_runs"]/100, prof2["batting_avg"], prof2["strike_rate"], prof2["sixes"]/5, prof2["fours"]/10]
                
                fig_radar = go.Figure()
                fig_radar.add_trace(go.Bar(name=player1, x=categories, y=v1, marker_color="#3B82F6"))
                fig_radar.add_trace(go.Bar(name=player2, x=categories, y=v2, marker_color="#F59E0B"))
                layout_radar = get_plotly_layout(f"{player1} vs {player2} Key Attributes", height=420)
                layout_radar["barmode"] = "group"
                fig_radar.update_layout(layout_radar)
                st.plotly_chart(fig_radar, use_container_width=True)

    # SUB-TAB 3: Leaderboards
    with tab_boards:
        st.markdown("#### 🏆 Tournament Leaderboards & Hall of Fame")
        
        tab_bat, tab_bowl = st.tabs(["🏏 Batting Leaderboards", "🎯 Bowling Leaderboards"])
        
        with tab_bat:
            bat_boards = get_batting_leaderboards(df_deliveries)
            col_t1, col_t2 = st.columns(2)
            
            with col_t1:
                st.markdown("**Top 10 Run Scorers (Orange Cap Contenders)**")
                top_run_df = bat_boards["top_scorers"].head(10)[["striker", "total_runs", "matches", "batting_avg", "strike_rate", "highest_score"]].copy()
                top_run_df.columns = ["Batsman", "Runs", "Matches", "Avg", "SR", "HS"]
                st.dataframe(top_run_df.style.background_gradient(subset=["Runs"], cmap="Oranges"), use_container_width=True)
                
                st.markdown("**Most Sixes Hit (Maximums)**")
                top_6_df = bat_boards["top_sixes"].head(10)[["striker", "sixes", "fours", "total_runs", "strike_rate"]].copy()
                top_6_df.columns = ["Batsman", "6s", "4s", "Runs", "SR"]
                st.dataframe(top_6_df.style.background_gradient(subset=["6s"], cmap="YlOrBr"), use_container_width=True)
                
            with col_t2:
                st.markdown("**Best Batting Strike Rates (Min 100 Balls)**")
                best_sr_df = bat_boards["best_sr"].head(10)[["striker", "strike_rate", "total_runs", "balls_faced", "sixes"]].copy()
                best_sr_df.columns = ["Batsman", "SR", "Runs", "Balls", "6s"]
                st.dataframe(best_sr_df.style.background_gradient(subset=["SR"], cmap="Greens"), use_container_width=True)
                
                st.markdown("**Best Batting Averages (Min 100 Balls)**")
                best_avg_df = bat_boards["best_avg"].head(10)[["striker", "batting_avg", "total_runs", "dismissals", "strike_rate"]].copy()
                best_avg_df.columns = ["Batsman", "Avg", "Runs", "Outs", "SR"]
                st.dataframe(best_avg_df.style.background_gradient(subset=["Avg"], cmap="Purples"), use_container_width=True)

        with tab_bowl:
            bowl_boards = get_bowling_leaderboards(df_deliveries)
            col_b1, col_b2 = st.columns(2)
            
            with col_b1:
                st.markdown("**Top 10 Wicket Takers (Purple Cap Contenders)**")
                top_w_df = bowl_boards["top_wickets"].head(10)[["bowler", "wickets", "overs", "economy", "bowling_sr"]].copy()
                top_w_df.columns = ["Bowler", "Wickets", "Overs", "Economy", "SR"]
                st.dataframe(top_w_df.style.background_gradient(subset=["Wickets"], cmap="Purples"), use_container_width=True)
                
                st.markdown("**Top Dot Ball Bowlers**")
                top_dot_df = bowl_boards["best_dot_pct"].head(10)[["bowler", "dot_pct", "wickets", "overs", "economy"]].copy()
                top_dot_df.columns = ["Bowler", "Dot %", "Wickets", "Overs", "Economy"]
                st.dataframe(top_dot_df.style.background_gradient(subset=["Dot %"], cmap="Blues"), use_container_width=True)
                
            with col_b2:
                st.markdown("**Best Economy Rates (Min 20 Overs)**")
                best_ec_df = bowl_boards["best_economy"].head(10)[["bowler", "economy", "wickets", "overs", "dot_pct"]].copy()
                best_ec_df.columns = ["Bowler", "Economy", "Wickets", "Overs", "Dot %"]
                st.dataframe(best_ec_df.style.background_gradient(subset=["Economy"], cmap="Greens_r"), use_container_width=True)
                
                st.markdown("**All-Time Best Bowling Figures in a Match**")
                best_fig_df = bowl_boards["top_match_figures"].copy()
                best_fig_df["Figures"] = best_fig_df["w"].astype(str) + "/" + best_fig_df["r"].astype(str)
                best_fig_df = best_fig_df[["bowler", "Figures", "w", "r"]].rename(columns={"bowler": "Bowler", "w": "Wickets", "r": "Runs Conceded"})
                st.dataframe(best_fig_df, use_container_width=True)
