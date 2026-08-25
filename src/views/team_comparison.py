import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from src.metrics import get_team_profile
from src.components.kpi_cards import render_kpi_row, render_insight_banner
from src.theme import get_plotly_layout, get_team_color

def render_team_comparison_view(df_matches, df_deliveries, filter_teams):
    st.markdown("### ⚔️ Franchise vs Franchise Head-to-Head Battle & Comparison")
    st.markdown("Compare any two IPL franchises head-to-head across direct clash records, overall metric profiles, venue dominance, and rivalry top performers.")
    
    if len(df_matches) == 0:
        st.warning("No match records found under active filters.")
        return
        
    # Quick Famous Rivalry Presets
    st.markdown("<div style='font-size: 0.85rem; color: #94a3b8; margin-bottom: 6px;'>🔥 <b>Famous IPL Rivalry Presets:</b></div>", unsafe_allow_html=True)
    rivalries = [
        ("🌟 El Clásico", "Chennai Super Kings", "Mumbai Indians"),
        ("👑 Southern Derby", "Chennai Super Kings", "Royal Challengers Bengaluru"),
        ("⚡ Royal Derby", "Royal Challengers Bengaluru", "Kolkata Knight Riders"),
        ("⚔️ Metro Clash", "Mumbai Indians", "Kolkata Knight Riders"),
        ("🛡️ Desert Clash", "Rajasthan Royals", "Sunrisers Hyderabad"),
        ("⚔️ Capital Rivalry", "Delhi Capitals", "Punjab Kings")
    ]
    
    cols_riv = st.columns(len(rivalries))
    for idx, (riv_name, t1, t2) in enumerate(rivalries):
        if t1 in filter_teams and t2 in filter_teams:
            if cols_riv[idx].button(riv_name, key=f"riv_btn_{idx}", use_container_width=True):
                st.session_state["comp_team_1"] = t1
                st.session_state["comp_team_2"] = t2
                st.rerun()

    # Team Selectors
    col_t1, col_t2 = st.columns(2)
    with col_t1:
        default_1 = st.session_state.get("comp_team_1", "Chennai Super Kings")
        if default_1 not in filter_teams:
            default_1 = filter_teams[0]
        team_a = st.selectbox("Select Franchise 1 (Team A):", options=filter_teams, index=filter_teams.index(default_1), key="select_comp_t1")
        st.session_state["comp_team_1"] = team_a
        
    with col_t2:
        default_2 = st.session_state.get("comp_team_2", "Mumbai Indians")
        if default_2 not in filter_teams or default_2 == team_a:
            other_teams = [t for t in filter_teams if t != team_a]
            default_2 = other_teams[0] if other_teams else filter_teams[0]
        team_b = st.selectbox("Select Franchise 2 (Team B):", options=filter_teams, index=filter_teams.index(default_2), key="select_comp_t2")
        st.session_state["comp_team_2"] = team_b

    if team_a == team_b:
        st.info("⚠️ Please select two different franchises to view comparison.")
        return

    color_a = get_team_color(team_a)
    color_b = get_team_color(team_b)

    # 1. Direct Head-to-Head Matches
    h2h_matches = df_matches[
        ((df_matches["team1"] == team_a) & (df_matches["team2"] == team_b)) |
        ((df_matches["team1"] == team_b) & (df_matches["team2"] == team_a))
    ].copy()
    
    total_clashes = len(h2h_matches)
    wins_a = int((h2h_matches["winner"] == team_a).sum())
    wins_b = int((h2h_matches["winner"] == team_b).sum())
    no_result = total_clashes - wins_a - wins_b
    
    win_pct_a = round((wins_a / total_clashes) * 100, 1) if total_clashes > 0 else 0
    win_pct_b = round((wins_b / total_clashes) * 100, 1) if total_clashes > 0 else 0
    
    st.markdown("---")
    st.markdown(f"#### 🏆 Direct Head-to-Head Record: **{team_a}** vs **{team_b}**")
    
    # Head-to-head KPI Cards
    kpi_h2h = [
        {"title": f"{team_a} Wins", "value": f"{wins_a}", "badge": f"{win_pct_a}% Win Rate", "icon": "🛡️"},
        {"title": "Total Clashes", "value": f"{total_clashes}", "subtitle": f"{no_result} Tied / No Result", "icon": "⚔️"},
        {"title": f"{team_b} Wins", "value": f"{wins_b}", "badge": f"{win_pct_b}% Win Rate", "icon": "🛡️"}
    ]
    render_kpi_row(kpi_h2h)
    
    # Visual: Win comparison bar & Donut
    col_chart1, col_chart2 = st.columns([3, 2])
    
    with col_chart1:
        fig_h2h_bar = go.Figure()
        fig_h2h_bar.add_trace(go.Bar(
            y=["Head-to-Head Clashes"],
            x=[wins_a],
            name=team_a,
            orientation="h",
            marker_color=color_a,
            text=[f"{team_a}: {wins_a} wins ({win_pct_a}%)"],
            textposition="auto",
            hovertemplate=f"<b>{team_a}</b>: {wins_a} wins ({win_pct_a}%)<extra></extra>"
        ))
        fig_h2h_bar.add_trace(go.Bar(
            y=["Head-to-Head Clashes"],
            x=[wins_b],
            name=team_b,
            orientation="h",
            marker_color=color_b,
            text=[f"{team_b}: {wins_b} wins ({win_pct_b}%)"],
            textposition="auto",
            hovertemplate=f"<b>{team_b}</b>: {wins_b} wins ({win_pct_b}%)<extra></extra>"
        ))
        if no_result > 0:
            fig_h2h_bar.add_trace(go.Bar(
                y=["Head-to-Head Clashes"],
                x=[no_result],
                name="No Result / Tie",
                orientation="h",
                marker_color="#64748B"
            ))
        layout_h2h = get_plotly_layout(f"{team_a} vs {team_b} Win Share", height=200)
        layout_h2h["barmode"] = "stack"
        fig_h2h_bar.update_layout(layout_h2h)
        st.plotly_chart(fig_h2h_bar, use_container_width=True)
        
    with col_chart2:
        if total_clashes > 0:
            fig_pie = go.Figure(data=[go.Pie(
                labels=[team_a, team_b] + (["No Result"] if no_result > 0 else []),
                values=[wins_a, wins_b] + ([no_result] if no_result > 0 else []),
                hole=0.6,
                marker_colors=[color_a, color_b] + (["#64748B"] if no_result > 0 else []),
                textinfo="percent+label",
                hovertemplate="<b>%{label}</b><br>Wins: %{value} (%{percent})<extra></extra>"
            )])
            layout_pie = get_plotly_layout("Win Distribution", height=200)
            fig_pie.update_layout(layout_pie)
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.info("No clash records found between these teams.")
            
    st.markdown("---")
    
    # 2. Side-by-Side Comprehensive Statistical Profile Comparison
    st.markdown("#### 📊 Side-by-Side Overall Franchise Intelligence Profile")
    
    prof_a = get_team_profile(df_matches, df_deliveries, team_a)
    prof_b = get_team_profile(df_matches, df_deliveries, team_b)
    
    if prof_a and prof_b:
        # Calculate extra team metrics
        deliv_a = df_deliveries[df_deliveries["batting_team"] == team_a]
        deliv_b = df_deliveries[df_deliveries["batting_team"] == team_b]
        
        fours_a = int(deliv_a["is_four"].sum()) if len(deliv_a) > 0 else 0
        fours_b = int(deliv_b["is_four"].sum()) if len(deliv_b) > 0 else 0
        
        sixes_a = int(deliv_a["is_six"].sum()) if len(deliv_a) > 0 else 0
        sixes_b = int(deliv_b["is_six"].sum()) if len(deliv_b) > 0 else 0
        
        bowl_a = df_deliveries[df_deliveries["bowling_team"] == team_a]
        bowl_b = df_deliveries[df_deliveries["bowling_team"] == team_b]
        
        wickets_a = int(bowl_a["is_bowler_wicket"].sum()) if len(bowl_a) > 0 else 0
        wickets_b = int(bowl_b["is_bowler_wicket"].sum()) if len(bowl_b) > 0 else 0
        
        # Chasing and Defending Win Rates
        m_a = df_matches[(df_matches["team1"] == team_a) | (df_matches["team2"] == team_a)]
        m_b = df_matches[(df_matches["team1"] == team_b) | (df_matches["team2"] == team_b)]
        
        chase_a = m_a[
            ((m_a["toss_winner"] == team_a) & (m_a["toss_decision"] == "field")) |
            ((m_a["toss_winner"] != team_a) & (m_a["toss_decision"] == "bat"))
        ]
        chase_b = m_b[
            ((m_b["toss_winner"] == team_b) & (m_b["toss_decision"] == "field")) |
            ((m_b["toss_winner"] != team_b) & (m_b["toss_decision"] == "bat"))
        ]
        
        chase_win_a = round(((chase_a["winner"] == team_a).sum() / max(1, len(chase_a))) * 100, 1) if len(chase_a) > 0 else 0
        chase_win_b = round(((chase_b["winner"] == team_b).sum() / max(1, len(chase_b))) * 100, 1) if len(chase_b) > 0 else 0
        
        defend_a = m_a[
            ((m_a["toss_winner"] == team_a) & (m_a["toss_decision"] == "bat")) |
            ((m_a["toss_winner"] != team_a) & (m_a["toss_decision"] == "field"))
        ]
        defend_b = m_b[
            ((m_b["toss_winner"] == team_b) & (m_b["toss_decision"] == "bat")) |
            ((m_b["toss_winner"] != team_b) & (m_b["toss_decision"] == "field"))
        ]
        
        defend_win_a = round(((defend_a["winner"] == team_a).sum() / max(1, len(defend_a))) * 100, 1) if len(defend_a) > 0 else 0
        defend_win_b = round(((defend_b["winner"] == team_b).sum() / max(1, len(defend_b))) * 100, 1) if len(defend_b) > 0 else 0
        
        comp_table_data = [
            {"Metric": "Matches Played", team_a: f"{prof_a['matches_played']:,}", team_b: f"{prof_b['matches_played']:,}", "Leader": team_a if prof_a['matches_played'] >= prof_b['matches_played'] else team_b},
            {"Metric": "All-Time Wins", team_a: f"{prof_a['wins']:,}", team_b: f"{prof_b['wins']:,}", "Leader": team_a if prof_a['wins'] >= prof_b['wins'] else team_b},
            {"Metric": "Win Percentage", team_a: f"{prof_a['win_pct']}%", team_b: f"{prof_b['win_pct']}%", "Leader": team_a if prof_a['win_pct'] >= prof_b['win_pct'] else team_b},
            {"Metric": "Average Score / Innings", team_a: f"{prof_a['avg_score']}", team_b: f"{prof_b['avg_score']}", "Leader": team_a if prof_a['avg_score'] >= prof_b['avg_score'] else team_b},
            {"Metric": "Highest Total", team_a: f"{prof_a['highest_score']}", team_b: f"{prof_b['highest_score']}", "Leader": team_a if prof_a['highest_score'] >= prof_b['highest_score'] else team_b},
            {"Metric": "Lowest Total", team_a: f"{prof_a['lowest_score']}", team_b: f"{prof_b['lowest_score']}", "Leader": team_a if prof_a['lowest_score'] >= prof_b['lowest_score'] else team_b},
            {"Metric": "Chasing Win % (Batting 2nd)", team_a: f"{chase_win_a}%", team_b: f"{chase_win_b}%", "Leader": team_a if chase_win_a >= chase_win_b else team_b},
            {"Metric": "Defending Win % (Batting 1st)", team_a: f"{defend_win_a}%", team_b: f"{defend_win_b}%", "Leader": team_a if defend_win_a >= defend_win_b else team_b},
            {"Metric": "Total Fours Hit", team_a: f"{fours_a:,}", team_b: f"{fours_b:,}", "Leader": team_a if fours_a >= fours_b else team_b},
            {"Metric": "Total Sixes Hit", team_a: f"{sixes_a:,}", team_b: f"{sixes_b:,}", "Leader": team_a if sixes_a >= sixes_b else team_b},
            {"Metric": "Total Wickets Taken", team_a: f"{wickets_a:,}", team_b: f"{wickets_b:,}", "Leader": team_a if wickets_a >= wickets_b else team_b}
        ]
        
        df_comp_table = pd.DataFrame(comp_table_data)
        
        col_tbl, col_bars = st.columns([1, 1])
        with col_tbl:
            st.dataframe(df_comp_table, use_container_width=True, height=440)
            
        with col_bars:
            # Grouped bar chart comparing normalized key indicators
            norm_metrics = ["Win %", "Chasing %", "Defending %", "Avg Score/2", "Wickets/20"]
            v_a = [prof_a['win_pct'], chase_win_a, defend_win_a, prof_a['avg_score']/2, wickets_a/20]
            v_b = [prof_b['win_pct'], chase_win_b, defend_win_b, prof_b['avg_score']/2, wickets_b/20]
            
            fig_compare_bars = go.Figure()
            fig_compare_bars.add_trace(go.Bar(
                x=norm_metrics,
                y=v_a,
                name=team_a,
                marker_color=color_a,
                hovertemplate=f"<b>{team_a}</b> - %{{x}}: %{{y:.1f}}<extra></extra>"
            ))
            fig_compare_bars.add_trace(go.Bar(
                x=norm_metrics,
                y=v_b,
                name=team_b,
                marker_color=color_b,
                hovertemplate=f"<b>{team_b}</b> - %{{x}}: %{{y:.1f}}<extra></extra>"
            ))
            layout_comp_b = get_plotly_layout(f"{team_a} vs {team_b} Strength Comparison", height=440)
            layout_comp_b["barmode"] = "group"
            fig_compare_bars.update_layout(layout_comp_b)
            st.plotly_chart(fig_compare_bars, use_container_width=True)

    st.markdown("---")

    # 3. Top Performers in this Specific Rivalry
    if total_clashes > 0:
        st.markdown(f"#### 🌟 Top Performers in **{team_a} vs {team_b}** Clashes")
        
        clash_match_ids = set(h2h_matches["match_id"])
        h2h_deliv = df_deliveries[df_deliveries["match_id"].isin(clash_match_ids)]
        
        col_riv_bat, col_riv_bowl = st.columns(2)
        
        with col_riv_bat:
            st.markdown(f"**Top Batsmen in {team_a} vs {team_b}**")
            riv_bat = h2h_deliv.groupby(["striker", "batting_team"]).agg(
                runs=("runs_off_bat", "sum"),
                balls=("is_legal_ball", "sum"),
                fours=("is_four", "sum"),
                sixes=("is_six", "sum"),
                innings=("match_id", "nunique")
            ).reset_index()
            riv_bat["strike_rate"] = ((riv_bat["runs"] / riv_bat["balls"].replace(0, np.nan)) * 100).round(1).fillna(0)
            top_riv_bat = riv_bat.sort_values(by="runs", ascending=False).head(8)
            top_riv_bat = top_riv_bat.rename(columns={
                "striker": "Batsman",
                "batting_team": "Franchise",
                "runs": "Runs",
                "innings": "Innings",
                "fours": "4s",
                "sixes": "6s",
                "strike_rate": "SR"
            })
            st.dataframe(top_riv_bat[["Batsman", "Franchise", "Runs", "Innings", "4s", "6s", "SR"]].style.background_gradient(subset=["Runs"], cmap="Oranges"), use_container_width=True)
            
        with col_riv_bowl:
            st.markdown(f"**Top Bowlers in {team_a} vs {team_b}**")
            riv_bowl = h2h_deliv.groupby(["bowler", "bowling_team"]).agg(
                wickets=("is_bowler_wicket", "sum"),
                runs=("total_runs", "sum"),
                balls=("is_legal_ball", "sum"),
                innings=("match_id", "nunique")
            ).reset_index()
            riv_bowl["overs"] = (riv_bowl["balls"] / 6).round(1)
            riv_bowl["economy"] = (riv_bowl["runs"] / (riv_bowl["balls"].replace(0, np.nan) / 6)).round(2).fillna(0)
            top_riv_bowl = riv_bowl.sort_values(by=["wickets", "runs"], ascending=[False, True]).head(8)
            top_riv_bowl = top_riv_bowl.rename(columns={
                "bowler": "Bowler",
                "bowling_team": "Franchise",
                "wickets": "Wickets",
                "overs": "Overs",
                "economy": "Economy"
            })
            st.dataframe(top_riv_bowl[["Bowler", "Franchise", "Wickets", "Overs", "Economy"]].style.background_gradient(subset=["Wickets"], cmap="Purples"), use_container_width=True)
            
        st.markdown("---")
        
        # 4. Complete Clash Match History List
        st.markdown(f"#### 📋 Complete Match History: **{team_a} vs {team_b}** ({total_clashes} Encounters)")
        display_history = h2h_matches[["date", "season", "venue", "toss_winner", "toss_decision", "winner", "result_type", "winner_runs", "winner_wickets", "player_of_match"]].copy()
        
        def format_margin(row):
            if row["result_type"] == "Runs" and row["winner_runs"] > 0:
                return f"by {row['winner_runs']} runs"
            elif row["result_type"] == "Wickets" and row["winner_wickets"] > 0:
                return f"by {row['winner_wickets']} wkts"
            elif row["result_type"] == "Super Over":
                return "Super Over"
            return row["result_type"]
            
        display_history["Margin"] = display_history.apply(format_margin, axis=1)
        display_history = display_history.rename(columns={
            "date": "Date",
            "season": "Season",
            "venue": "Venue",
            "toss_winner": "Toss Winner",
            "toss_decision": "Toss Decision",
            "winner": "Match Winner",
            "player_of_match": "Player of Match"
        })
        
        st.dataframe(
            display_history[["Date", "Season", "Venue", "Match Winner", "Margin", "Toss Winner", "Toss Decision", "Player of Match"]].sort_values(by="Date", ascending=False),
            use_container_width=True
        )
