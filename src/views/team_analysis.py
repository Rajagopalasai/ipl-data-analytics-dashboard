import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from src.metrics import get_team_profile
from src.components.kpi_cards import render_kpi_row, render_insight_banner
from src.components.charts import (
    plot_team_season_trend,
    plot_team_runs_comparison,
    plot_head_to_head
)
from src.theme import get_plotly_layout, get_team_color

def render_team_analysis_view(df_matches, df_deliveries, filter_teams):
    st.markdown("### 🛡️ Franchise Diagnostics & Head-to-Head Duels")
    st.markdown("Analyze team performance metrics, historical win rates, scoring balance, and franchise rivalry records.")
    
    if len(df_matches) == 0:
        st.warning("No match data available for active filters.")
        return
        
    tab_team_prof, tab_rivalry = st.tabs([
        "🛡️ Franchise Diagnostics",
        "⚔️ Franchise Rivalry Duel"
    ])
    
    # TAB 1: Team Profile
    with tab_team_prof:
        # Quick Team Chips
        popular_teams = ["Chennai Super Kings", "Mumbai Indians", "Royal Challengers Bengaluru", "Kolkata Knight Riders", "Rajasthan Royals", "Delhi Capitals", "Sunrisers Hyderabad", "Gujarat Titans"]
        available_pop_teams = [t for t in popular_teams if t in filter_teams]
        
        if available_pop_teams:
            st.markdown("<div style='font-size: 0.82rem; color: #94a3b8; margin-bottom: 6px;'>⭐ <b>Quick Select Franchise:</b></div>", unsafe_allow_html=True)
            pop_cols = st.columns(min(len(available_pop_teams), 8))
            for idx, t_name in enumerate(available_pop_teams[:8]):
                short_name = t_name.replace("Super Kings", "CSK").replace("Indians", "MI").replace("Royal Challengers Bengaluru", "RCB").replace("Knight Riders", "KKR").replace("Rajasthan Royals", "RR").replace("Capitals", "DC").replace("Sunrisers Hyderabad", "SRH").replace("Gujarat Titans", "GT")
                if pop_cols[idx].button(short_name, key=f"quick_t_{t_name}", use_container_width=True):
                    st.session_state["selected_team_name"] = t_name
                    st.rerun()

        # Team Selector
        col_sel, _ = st.columns([1, 2])
        with col_sel:
            current_t = st.session_state.get("selected_team_name", "Chennai Super Kings")
            if current_t not in filter_teams:
                current_t = filter_teams[0]
                
            selected_team = st.selectbox(
                "Select Franchise to Inspect:",
                options=filter_teams,
                index=filter_teams.index(current_t),
                key="single_team_select"
            )
            st.session_state["selected_team_name"] = selected_team
            
        profile = get_team_profile(df_matches, df_deliveries, selected_team)
        
        if not profile:
            st.warning(f"No records available for {selected_team} with the active filter configuration.")
        else:
            # Team KPI Cards
            kpis_1 = [
                {"title": "Matches Played", "value": f"{profile['matches_played']}", "subtitle": "Total games", "icon": "🏟️"},
                {"title": "Matches Won", "value": f"{profile['wins']}", "subtitle": f"{profile['losses']} losses", "icon": "🏆"},
                {"title": "Win Percentage", "value": f"{profile['win_pct']}%", "badge": "Franchise Win Rate", "icon": "📈"},
                {"title": "Average Score", "value": f"{profile['avg_score']}", "subtitle": "Runs per innings", "icon": "🏏"}
            ]
            render_kpi_row(kpis_1)
            
            st.markdown("<div style='margin-top: 12px;'></div>", unsafe_allow_html=True)
            
            kpis_2 = [
                {"title": "Highest Innings Total", "value": f"{profile['highest_score']}", "subtitle": "Top score recorded", "icon": "🚀"},
                {"title": "Lowest Innings Total", "value": f"{profile['lowest_score']}", "subtitle": "Lowest score recorded", "icon": "📉"},
                {"title": "Avg Wickets Lost", "value": f"{profile['avg_wickets_lost']}", "subtitle": "Per batting innings", "icon": "🎯"},
                {"title": "Net Record", "value": f"{profile['wins']}W - {profile['losses']}L", "badge": selected_team, "icon": "⚔️"}
            ]
            render_kpi_row(kpis_2)
            
            render_insight_banner(
                f"{selected_team} Summary",
                f"<b>{selected_team}</b> maintains an overall win rate of <b>{profile['win_pct']}%</b> with an average innings score of <b>{profile['avg_score']} runs</b> and a peak total of <b>{profile['highest_score']}</b>."
            )
            
            # Charts: Season Wins Trend & Runs Scored vs Conceded
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(plot_team_season_trend(profile["season_performance"], selected_team), use_container_width=True)
            with col2:
                st.plotly_chart(plot_team_runs_comparison(profile["runs_comparison"], selected_team), use_container_width=True)
                
            st.markdown("---")
            
            # Head-to-Head Section
            st.markdown(f"#### ⚔️ {selected_team} - Head-to-Head Records")
            col_h2h_chart, col_h2h_tbl = st.columns([3, 2])
            
            with col_h2h_chart:
                st.plotly_chart(plot_head_to_head(profile["head_to_head"], selected_team), use_container_width=True)
                
            with col_h2h_tbl:
                st.markdown("**Head-to-Head Statistics Table**")
                df_display_h2h = profile["head_to_head"].copy()
                df_display_h2h.columns = ["Opponent", "Played", "Won", "Lost", "Win %"]
                st.dataframe(
                    df_display_h2h.style.background_gradient(subset=["Win %"], cmap="Blues"),
                    use_container_width=True,
                    height=380
                )

    # TAB 2: Rivalry Duel
    with tab_rivalry:
        st.markdown("#### ⚔️ Head-to-Head Rivalry Duel Analyzer")
        col_t1, col_t2 = st.columns(2)
        with col_t1:
            t1_default = "Chennai Super Kings" if "Chennai Super Kings" in filter_teams else filter_teams[0]
            team1 = st.selectbox("Select Franchise 1:", options=filter_teams, index=filter_teams.index(t1_default), key="duel_t1")
        with col_t2:
            t2_default = "Mumbai Indians" if "Mumbai Indians" in filter_teams else (filter_teams[1] if len(filter_teams) > 1 else filter_teams[0])
            team2 = st.selectbox("Select Franchise 2:", options=filter_teams, index=filter_teams.index(t2_default), key="duel_t2")
            
        if team1 == team2:
            st.info("Please select two distinct franchises to compare rivalry statistics.")
        else:
            # Matches between team1 and team2
            rivalry_m = df_matches[
                ((df_matches["team1"] == team1) & (df_matches["team2"] == team2)) |
                ((df_matches["team1"] == team2) & (df_matches["team2"] == team1))
            ].copy()
            
            r_total = len(rivalry_m)
            if r_total == 0:
                st.info(f"No match fixtures recorded between {team1} and {team2} under current filters.")
            else:
                t1_wins = (rivalry_m["winner"] == team1).sum()
                t2_wins = (rivalry_m["winner"] == team2).sum()
                no_res = r_total - t1_wins - t2_wins
                
                t1_win_pct = round((t1_wins / r_total) * 100, 1)
                t2_win_pct = round((t2_wins / r_total) * 100, 1)
                
                # Rivalry KPIs
                riv_kpis = [
                    {"title": f"{team1} Wins", "value": f"{t1_wins}", "badge": f"{t1_win_pct}% Win Rate", "icon": "👑"},
                    {"title": "Total Rivalry Clashes", "value": f"{r_total}", "subtitle": f"{no_res} ties/NR", "icon": "⚔️"},
                    {"title": f"{team2} Wins", "value": f"{t2_wins}", "badge": f"{t2_win_pct}% Win Rate", "icon": "👑"}
                ]
                render_kpi_row(riv_kpis)
                
                # Visual comparison
                fig_riv = go.Figure()
                fig_riv.add_trace(go.Bar(
                    y=["Head-to-Head Wins"],
                    x=[t1_wins],
                    name=team1,
                    orientation="h",
                    marker_color=get_team_color(team1)
                ))
                fig_riv.add_trace(go.Bar(
                    y=["Head-to-Head Wins"],
                    x=[t2_wins],
                    name=team2,
                    orientation="h",
                    marker_color=get_team_color(team2)
                ))
                layout_riv = get_plotly_layout(f"{team1} vs {team2} Win Distribution", height=220)
                layout_riv["barmode"] = "stack"
                fig_riv.update_layout(layout_riv)
                st.plotly_chart(fig_riv, use_container_width=True)
                
                st.markdown(f"**Recent Clash Encounters ({team1} vs {team2})**")
                display_clashes = rivalry_m[["date", "season", "venue", "toss_winner", "toss_decision", "winner", "result_type", "player_of_match"]].copy()
                display_clashes.columns = ["Date", "Season", "Venue", "Toss Winner", "Toss Choice", "Match Winner", "Result Margin", "Player of Match"]
                st.dataframe(display_clashes.sort_values(by="Date", ascending=False), use_container_width=True)
