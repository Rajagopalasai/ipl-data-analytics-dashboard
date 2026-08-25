import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from src.theme import get_plotly_layout, get_team_color, TEAM_COLORS, DEFAULT_CHART_COLORS

def plot_matches_by_season(df_season_matches):
    """Line / Bar chart of matches played across seasons."""
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df_season_matches["season"].astype(str),
        y=df_season_matches["matches"],
        marker=dict(
            color=df_season_matches["matches"],
            colorscale="Blues",
            line=dict(color="rgba(255,255,255,0.2)", width=1)
        ),
        text=df_season_matches["matches"],
        textposition="auto",
        hovertemplate="<b>Season %{x}</b><br>Matches: %{y}<extra></extra>"
    ))
    
    layout = get_plotly_layout("Matches Played per Season", height=380)
    layout["xaxis"]["title"] = "Season"
    layout["yaxis"]["title"] = "Total Matches"
    fig.update_layout(layout)
    return fig

def plot_wins_by_team(df_wins):
    """Horizontal bar chart showing total wins by team with franchise colors."""
    df_sorted = df_wins.sort_values(by="wins", ascending=True)
    colors = [get_team_color(t) for t in df_sorted["team"]]
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=df_sorted["team"],
        x=df_sorted["wins"],
        orientation="h",
        marker=dict(
            color=colors,
            line=dict(color="rgba(255,255,255,0.2)", width=1)
        ),
        text=df_sorted["wins"],
        textposition="auto",
        hovertemplate="<b>%{y}</b><br>Wins: %{x}<extra></extra>"
    ))
    
    layout = get_plotly_layout("All-Time Match Wins by Team", height=450)
    layout["xaxis"]["title"] = "Match Wins"
    layout["yaxis"]["title"] = ""
    fig.update_layout(layout)
    return fig

def plot_runs_and_wickets_trend(df_runs_wickets):
    """Dual-axis line chart for runs and wickets across seasons."""
    fig = go.Figure()
    
    # Runs Trace
    fig.add_trace(go.Scatter(
        x=df_runs_wickets["season"].astype(str),
        y=df_runs_wickets["total_runs"],
        name="Total Runs",
        mode="lines+markers",
        line=dict(color="#F59E0B", width=3),
        marker=dict(size=8, symbol="circle"),
        hovertemplate="<b>Season %{x}</b><br>Runs: %{y:,}<extra></extra>"
    ))
    
    # Wickets Trace (secondary axis)
    fig.add_trace(go.Scatter(
        x=df_runs_wickets["season"].astype(str),
        y=df_runs_wickets["total_wickets"],
        name="Total Wickets",
        mode="lines+markers",
        yaxis="y2",
        line=dict(color="#06B6D4", width=3, dash="dot"),
        marker=dict(size=8, symbol="diamond"),
        hovertemplate="<b>Season %{x}</b><br>Wickets: %{y:,}<extra></extra>"
    ))
    
    layout = get_plotly_layout("Season Scoring & Wickets Evolution", height=400)
    layout["xaxis"]["title"] = "Season"
    layout["yaxis"]["title"] = "Total Runs"
    layout["yaxis2"] = dict(
        title=dict(text="Total Wickets", font=dict(size=11, color="#06B6D4")),
        overlaying="y",
        side="right",
        gridcolor="rgba(0,0,0,0)",
        tickfont=dict(size=10, color="#06B6D4")
    )
    fig.update_layout(layout)
    return fig

def plot_team_season_trend(df_season_perf, team_name):
    """Bar & line chart showing a team's season-wise wins and win %."""
    color = get_team_color(team_name)
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=df_season_perf["season"].astype(str),
        y=df_season_perf["wins"],
        name="Wins",
        marker=dict(color=color, opacity=0.85, line=dict(color="rgba(255,255,255,0.2)", width=1)),
        text=df_season_perf["wins"],
        textposition="auto",
        hovertemplate="<b>Season %{x}</b><br>Wins: %{y}<extra></extra>"
    ))
    
    fig.add_trace(go.Scatter(
        x=df_season_perf["season"].astype(str),
        y=df_season_perf["win_pct"],
        name="Win %",
        yaxis="y2",
        mode="lines+markers",
        line=dict(color="#10B981", width=3),
        marker=dict(size=7),
        hovertemplate="<b>Season %{x}</b><br>Win Rate: %{y}%<extra></extra>"
    ))
    
    layout = get_plotly_layout(f"{team_name} - Season-by-Season Performance", height=380)
    layout["xaxis"]["title"] = "Season"
    layout["yaxis"]["title"] = "Wins"
    layout["yaxis2"] = dict(
        title=dict(text="Win %", font=dict(size=11, color="#10B981")),
        overlaying="y",
        side="right",
        range=[0, 100],
        gridcolor="rgba(0,0,0,0)",
        tickfont=dict(size=10, color="#10B981")
    )
    fig.update_layout(layout)
    return fig

def plot_team_runs_comparison(df_runs_comp, team_name):
    """Bar chart comparing runs scored vs runs conceded by a team per season."""
    color = get_team_color(team_name)
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=df_runs_comp["season"].astype(str),
        y=df_runs_comp["runs_scored"],
        name="Runs Scored",
        marker=dict(color=color, line=dict(color="rgba(255,255,255,0.2)", width=1)),
        hovertemplate="<b>Season %{x}</b><br>Scored: %{y:,}<extra></extra>"
    ))
    
    fig.add_trace(go.Bar(
        x=df_runs_comp["season"].astype(str),
        y=df_runs_comp["runs_conceded"],
        name="Runs Conceded",
        marker=dict(color="#EF4444", line=dict(color="rgba(255,255,255,0.2)", width=1)),
        hovertemplate="<b>Season %{x}</b><br>Conceded: %{y:,}<extra></extra>"
    ))
    
    layout = get_plotly_layout(f"{team_name} - Runs Scored vs Conceded", height=380)
    layout["barmode"] = "group"
    layout["xaxis"]["title"] = "Season"
    layout["yaxis"]["title"] = "Runs"
    fig.update_layout(layout)
    return fig

def plot_head_to_head(df_h2h, team_name):
    """Horizontal stacked bar chart for Head-to-Head win/loss records."""
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        y=df_h2h["opponent"],
        x=df_h2h["wins"],
        name=f"{team_name} Wins",
        orientation="h",
        marker=dict(color=get_team_color(team_name)),
        hovertemplate="<b>Vs %{y}</b><br>Won: %{x}<extra></extra>"
    ))
    
    fig.add_trace(go.Bar(
        y=df_h2h["opponent"],
        x=df_h2h["losses"],
        name="Opponent Wins",
        orientation="h",
        marker=dict(color="#64748B"),
        hovertemplate="<b>Vs %{y}</b><br>Lost: %{x}<extra></extra>"
    ))
    
    layout = get_plotly_layout(f"{team_name} Head-to-Head Comparison", height=420)
    layout["barmode"] = "stack"
    layout["xaxis"]["title"] = "Matches"
    layout["yaxis"]["autorange"] = "reversed"
    fig.update_layout(layout)
    return fig

def plot_strike_rate_vs_runs(df_batting, min_balls=100):
    """Scatter plot: Strike Rate vs Runs Scored with quadrant division."""
    qualified = df_batting[df_batting["balls_faced"] >= min_balls].copy()
    if len(qualified) == 0:
        qualified = df_batting.copy()
        
    avg_sr = qualified["strike_rate"].median() if len(qualified) > 0 else 130
    avg_runs = qualified["total_runs"].median() if len(qualified) > 0 else 1000
    
    fig = px.scatter(
        qualified,
        x="total_runs",
        y="strike_rate",
        hover_name="striker",
        hover_data={"total_runs": True, "strike_rate": True, "batting_avg": True, "balls_faced": True, "sixes": True},
        size="sixes",
        color="batting_avg",
        color_continuous_scale="Viridis",
        labels={"total_runs": "Total Runs Scored", "strike_rate": "Batting Strike Rate", "batting_avg": "Average"}
    )
    
    # Add benchmark median lines
    fig.add_vline(x=avg_runs, line_dash="dash", line_color="rgba(255,255,255,0.25)", annotation_text=f"Median Runs ({int(avg_runs)})")
    fig.add_hline(y=avg_sr, line_dash="dash", line_color="rgba(255,255,255,0.25)", annotation_text=f"Median SR ({avg_sr:.1f})")
    
    layout = get_plotly_layout("Strike Rate vs Runs Volume (Batsmen Quadrant)", height=450)
    fig.update_layout(layout)
    return fig

def plot_economy_vs_wickets(df_bowling, min_balls=120):
    """Scatter plot: Bowling Economy vs Wickets Taken."""
    qualified = df_bowling[df_bowling["balls_bowled"] >= min_balls].copy()
    if len(qualified) == 0:
        qualified = df_bowling.copy()
        
    avg_econ = qualified["economy"].median() if len(qualified) > 0 else 8.0
    avg_wickets = qualified["wickets"].median() if len(qualified) > 0 else 20
    
    fig = px.scatter(
        qualified,
        x="wickets",
        y="economy",
        hover_name="bowler",
        hover_data={"wickets": True, "economy": True, "bowling_sr": True, "dot_pct": True, "overs": True},
        size="dot_balls",
        color="dot_pct",
        color_continuous_scale="Plasma",
        labels={"wickets": "Total Wickets Taken", "economy": "Economy Rate (RPO)", "dot_pct": "Dot Ball %"}
    )
    
    fig.add_vline(x=avg_wickets, line_dash="dash", line_color="rgba(255,255,255,0.25)", annotation_text=f"Median Wickets ({int(avg_wickets)})")
    fig.add_hline(y=avg_econ, line_dash="dash", line_color="rgba(255,255,255,0.25)", annotation_text=f"Median Economy ({avg_econ:.1f})")
    
    layout = get_plotly_layout("Bowling Economy vs Wickets Taken (Bowlers Quadrant)", height=450)
    layout["yaxis"]["autorange"] = "reversed" # Lower economy is better
    fig.update_layout(layout)
    return fig

def plot_boundary_distribution(df_deliveries):
    """Donut chart showing distribution of runs (4s, 6s, 1s/2s/3s, Extras)."""
    if len(df_deliveries) == 0:
        return go.Figure()
        
    runs_4s = int((df_deliveries["runs_off_bat"] == 4).sum() * 4)
    runs_6s = int((df_deliveries["runs_off_bat"] == 6).sum() * 6)
    runs_singles = int(df_deliveries[df_deliveries["runs_off_bat"].isin([1, 2, 3])]["runs_off_bat"].sum())
    runs_extras = int(df_deliveries["extras"].sum())
    
    labels = ["Runs in Fours (4s)", "Runs in Sixes (6s)", "Running Runs (1s, 2s, 3s)", "Extras"]
    values = [runs_4s, runs_6s, runs_singles, runs_extras]
    colors = ["#3B82F6", "#F59E0B", "#10B981", "#8B5CF6"]
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.55,
        marker=dict(colors=colors, line=dict(color="#0f172a", width=2)),
        textinfo="percent+label",
        hovertemplate="<b>%{label}</b><br>Runs: %{value:,} (%{percent})<extra></extra>"
    )])
    
    layout = get_plotly_layout("Boundary & Run Distribution", height=380)
    fig.update_layout(layout)
    return fig

def plot_toss_decision_donut(toss_metrics):
    """Donut chart of Toss Decisions (Bat vs Field)."""
    df_dec = toss_metrics["toss_decisions"]
    colors = ["#3B82F6", "#F59E0B"]
    
    fig = go.Figure(data=[go.Pie(
        labels=df_dec["decision"].str.capitalize(),
        values=df_dec["count"],
        hole=0.6,
        marker=dict(colors=colors, line=dict(color="#0f172a", width=2)),
        textinfo="percent+label",
        hovertemplate="<b>%{label}</b><br>Count: %{value:,} matches (%{percent})<extra></extra>"
    )])
    
    layout = get_plotly_layout("Overall Toss Decisions", height=360)
    fig.update_layout(layout)
    return fig

def plot_toss_by_season(df_toss_season):
    """Grouped bar chart of toss decisions by season."""
    fig = px.bar(
        df_toss_season,
        x=df_toss_season["season"].astype(str),
        y="count",
        color="toss_decision",
        barmode="group",
        color_discrete_map={"bat": "#F59E0B", "field": "#3B82F6"},
        labels={"count": "Toss Wins", "season": "Season", "toss_decision": "Decision"}
    )
    layout = get_plotly_layout("Toss Decisions by Season", height=380)
    fig.update_layout(layout)
    return fig

def plot_venue_analysis(df_venues, top_n=15):
    """Grouped bar chart: Bat 1st vs Chasing Win % across top venues."""
    top_venues = df_venues.head(top_n).copy()
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=top_venues["venue"],
        x=top_venues["bat_first_win_pct"],
        name="Batting First Win %",
        orientation="h",
        marker=dict(color="#F59E0B"),
        hovertemplate="<b>%{y}</b><br>Bat 1st Win: %{x}%<extra></extra>"
    ))
    
    fig.add_trace(go.Bar(
        y=top_venues["venue"],
        x=top_venues["chasing_win_pct"],
        name="Chasing Win %",
        orientation="h",
        marker=dict(color="#3B82F6"),
        hovertemplate="<b>%{y}</b><br>Chasing Win: %{x}%<extra></extra>"
    ))
    
    layout = get_plotly_layout(f"Top {top_n} Venues - Bat First vs Chasing Win Rate", height=500)
    layout["barmode"] = "group"
    layout["xaxis"]["title"] = "Win Percentage (%)"
    layout["yaxis"]["autorange"] = "reversed"
    fig.update_layout(layout)
    return fig
