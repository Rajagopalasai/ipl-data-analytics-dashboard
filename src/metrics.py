import pandas as pd
import numpy as np

def compute_overview_kpis(df_matches, df_deliveries):
    """Calculates top-level KPI metrics for the Overview section."""
    total_matches = len(df_matches)
    total_seasons = df_matches["season"].nunique() if total_matches > 0 else 0
    
    # Teams
    teams1 = df_matches["team1"].dropna().unique()
    teams2 = df_matches["team2"].dropna().unique()
    total_teams = len(set(teams1).union(set(teams2)))
    
    total_runs = int(df_deliveries["total_runs"].sum()) if len(df_deliveries) > 0 else 0
    total_wickets = int(df_deliveries["is_wicket"].sum()) if len(df_deliveries) > 0 else 0
    
    batsmen = df_deliveries["striker"].dropna().unique()
    bowlers = df_deliveries["bowler"].dropna().unique()
    total_players = len(set(batsmen).union(set(bowlers)))
    
    # Highest Team Score
    if len(df_deliveries) > 0:
        team_innings_scores = df_deliveries.groupby(["match_id", "innings", "batting_team"])["total_runs"].sum().reset_index()
        if len(team_innings_scores) > 0:
            highest_score_row = team_innings_scores.sort_values(by="total_runs", ascending=False).iloc[0]
            highest_team_score = int(highest_score_row["total_runs"])
            highest_scoring_team = highest_score_row["batting_team"]
        else:
            highest_team_score, highest_scoring_team = 0, "N/A"
    else:
        highest_team_score, highest_scoring_team = 0, "N/A"
        
    # Most Successful Team
    if total_matches > 0:
        win_counts = df_matches["winner"].value_counts()
        most_successful_team = win_counts.index[0] if len(win_counts) > 0 else "N/A"
        most_successful_wins = int(win_counts.iloc[0]) if len(win_counts) > 0 else 0
    else:
        most_successful_team, most_successful_wins = "N/A", 0
        
    return {
        "total_matches": total_matches,
        "total_seasons": total_seasons,
        "total_teams": total_teams,
        "total_runs": total_runs,
        "total_wickets": total_wickets,
        "total_players": total_players,
        "highest_team_score": highest_team_score,
        "highest_scoring_team": highest_scoring_team,
        "most_successful_team": most_successful_team,
        "most_successful_wins": most_successful_wins
    }

def get_matches_by_season(df_matches):
    """Returns match count per season."""
    if len(df_matches) == 0:
        return pd.DataFrame(columns=["season", "matches"])
    res = df_matches.groupby("season")["match_id"].count().reset_index()
    res.columns = ["season", "matches"]
    return res.sort_values("season")

def get_wins_by_team(df_matches):
    """Returns total wins per team."""
    if len(df_matches) == 0:
        return pd.DataFrame(columns=["team", "wins"])
    res = df_matches["winner"].value_counts().reset_index()
    res.columns = ["team", "wins"]
    return res

def get_runs_and_wickets_by_season(df_deliveries):
    """Returns runs and wickets aggregated per season."""
    if len(df_deliveries) == 0:
        return pd.DataFrame(columns=["season", "total_runs", "total_wickets", "run_rate"])
    res = df_deliveries.groupby("season").agg(
        total_runs=("total_runs", "sum"),
        total_wickets=("is_wicket", "sum"),
        legal_balls=("is_legal_ball", "sum")
    ).reset_index()
    res["run_rate"] = (res["total_runs"] / (res["legal_balls"] / 6)).round(2)
    return res.sort_values("season")

def get_team_profile(df_matches, df_deliveries, team_name):
    """Computes comprehensive metrics for a specific team."""
    team_matches = df_matches[(df_matches["team1"] == team_name) | (df_matches["team2"] == team_name)]
    matches_played = len(team_matches)
    
    if matches_played == 0:
        return None
        
    wins = int((team_matches["winner"] == team_name).sum())
    losses = int(matches_played - wins - (team_matches["result_type"] == "No Result").sum())
    win_pct = round((wins / matches_played) * 100, 1)
    
    # Team innings scores
    team_batting = df_deliveries[df_deliveries["batting_team"] == team_name]
    if len(team_batting) > 0:
        match_scores = team_batting.groupby(["match_id", "innings"])["total_runs"].sum()
        avg_score = round(match_scores.mean(), 1)
        highest_score = int(match_scores.max())
        lowest_score = int(match_scores.min())
    else:
        avg_score, highest_score, lowest_score = 0, 0, 0
        
    # Team wickets conceded/lost
    if len(team_batting) > 0:
        match_wickets = team_batting.groupby(["match_id", "innings"])["is_wicket"].sum()
        avg_wickets_lost = round(match_wickets.mean(), 1)
    else:
        avg_wickets_lost = 0
        
    # Season-wise performance
    season_perf = []
    for season, s_group in team_matches.groupby("season"):
        s_played = len(s_group)
        s_wins = int((s_group["winner"] == team_name).sum())
        s_win_pct = round((s_wins / s_played) * 100, 1) if s_played > 0 else 0
        season_perf.append({
            "season": season,
            "matches": s_played,
            "wins": s_wins,
            "win_pct": s_win_pct
        })
    df_season_perf = pd.DataFrame(season_perf).sort_values("season")
    
    # Head-to-head comparison
    h2h_list = []
    opponents = set(team_matches["team1"]).union(set(team_matches["team2"])) - {team_name}
    for opp in sorted(list(opponents)):
        opp_matches = team_matches[(team_matches["team1"] == opp) | (team_matches["team2"] == opp)]
        opp_played = len(opp_matches)
        opp_wins = int((opp_matches["winner"] == team_name).sum())
        opp_losses = int((opp_matches["winner"] == opp).sum())
        opp_win_pct = round((opp_wins / opp_played) * 100, 1) if opp_played > 0 else 0
        h2h_list.append({
            "opponent": opp,
            "played": opp_played,
            "wins": opp_wins,
            "losses": opp_losses,
            "win_pct": opp_win_pct
        })
    df_h2h = pd.DataFrame(h2h_list).sort_values(by="played", ascending=False)
    
    # Runs scored vs Runs conceded by season
    team_bowling = df_deliveries[df_deliveries["bowling_team"] == team_name]
    runs_scored_s = team_batting.groupby("season")["total_runs"].sum().reset_index(name="runs_scored")
    runs_conceded_s = team_bowling.groupby("season")["total_runs"].sum().reset_index(name="runs_conceded")
    runs_comp = pd.merge(runs_scored_s, runs_conceded_s, on="season", how="outer").fillna(0).sort_values("season")
    
    return {
        "team_name": team_name,
        "matches_played": matches_played,
        "wins": wins,
        "losses": losses,
        "win_pct": win_pct,
        "avg_score": avg_score,
        "highest_score": highest_score,
        "lowest_score": lowest_score,
        "avg_wickets_lost": avg_wickets_lost,
        "season_performance": df_season_perf,
        "head_to_head": df_h2h,
        "runs_comparison": runs_comp
    }

def get_player_profile(df_deliveries, player_name):
    """Computes comprehensive batting & bowling statistics for a specific player."""
    batting_df = df_deliveries[df_deliveries["striker"] == player_name]
    bowling_df = df_deliveries[df_deliveries["bowler"] == player_name]
    
    if len(batting_df) == 0 and len(bowling_df) == 0:
        return None
        
    # Matches as batsman or bowler
    bat_matches = set(batting_df["match_id"].unique())
    bowl_matches = set(bowling_df["match_id"].unique())
    total_matches = len(bat_matches.union(bowl_matches))
    
    # Batting Metrics
    total_runs = int(batting_df["runs_off_bat"].sum())
    legal_balls_faced = int(batting_df[batting_df["wides"] == 0]["is_legal_ball"].count())
    fours = int(batting_df["is_four"].sum())
    sixes = int(batting_df["is_six"].sum())
    dots_batted = int(batting_df[batting_df["runs_off_bat"] == 0].shape[0])
    
    # Dismissals
    dismissals = int(df_deliveries[df_deliveries["player_dismissed"] == player_name].shape[0])
    batting_avg = round(total_runs / dismissals, 2) if dismissals > 0 else (float(total_runs) if total_runs > 0 else 0.0)
    strike_rate = round((total_runs / legal_balls_faced) * 100, 2) if legal_balls_faced > 0 else 0.0
    
    # Highest Score & 50s/100s
    innings_scores = batting_df.groupby(["match_id", "innings"])["runs_off_bat"].sum().reset_index()
    if len(innings_scores) > 0:
        # Check if dismissed in highest score inning
        highest_score_val = innings_scores["runs_off_bat"].max()
        fifties = int(((innings_scores["runs_off_bat"] >= 50) & (innings_scores["runs_off_bat"] < 100)).sum())
        hundreds = int((innings_scores["runs_off_bat"] >= 100).sum())
    else:
        highest_score_val, fifties, hundreds = 0, 0, 0
        
    # Bowling Metrics
    bowling_runs = int(bowling_df["total_runs"].sum() - bowling_df["byes"].sum() - bowling_df["legbyes"].sum())
    legal_balls_bowled = int(bowling_df["is_legal_ball"].sum())
    wickets = int(bowling_df["is_bowler_wicket"].sum())
    overs_bowled = round(legal_balls_bowled / 6, 1)
    
    economy = round((bowling_runs / (legal_balls_bowled / 6)), 2) if legal_balls_bowled > 0 else 0.0
    bowling_sr = round(legal_balls_bowled / wickets, 2) if wickets > 0 else 0.0
    bowling_avg = round(bowling_runs / wickets, 2) if wickets > 0 else 0.0
    dot_balls_bowled = int(bowling_df[bowling_df["total_runs"] == 0].shape[0])
    dot_ball_pct = round((dot_balls_bowled / max(1, len(bowling_df))) * 100, 1) if len(bowling_df) > 0 else 0.0
    
    # Best Bowling in a match
    if len(bowling_df) > 0:
        match_bowl = bowling_df.groupby("match_id").agg(
            w=("is_bowler_wicket", "sum"),
            r=("total_runs", lambda x: sum(x))
        ).reset_index()
        best_match = match_bowl.sort_values(by=["w", "r"], ascending=[False, True]).iloc[0]
        best_bowling_figures = f"{int(best_match['w'])}/{int(best_match['r'])}"
    else:
        best_bowling_figures = "N/A"
        
    # Season-wise runs for player
    season_batting = batting_df.groupby("season").agg(
        runs=("runs_off_bat", "sum"),
        balls=("is_legal_ball", "sum"),
        fours=("is_four", "sum"),
        sixes=("is_six", "sum")
    ).reset_index()
    season_batting["strike_rate"] = ((season_batting["runs"] / season_batting["balls"]) * 100).round(1).fillna(0)
    
    # Dismissal modes
    dismissal_modes = df_deliveries[df_deliveries["player_dismissed"] == player_name]["wicket_type"].value_counts().reset_index()
    dismissal_modes.columns = ["wicket_type", "count"]
    
    return {
        "player_name": player_name,
        "matches": total_matches,
        "total_runs": total_runs,
        "balls_faced": legal_balls_faced,
        "batting_avg": batting_avg,
        "strike_rate": strike_rate,
        "highest_score": int(highest_score_val),
        "dismissals": dismissals,
        "fifties": fifties,
        "hundreds": hundreds,
        "fours": fours,
        "sixes": sixes,
        "wickets": wickets,
        "overs_bowled": overs_bowled,
        "economy": economy,
        "bowling_sr": bowling_sr,
        "bowling_avg": bowling_avg,
        "best_bowling": best_bowling_figures,
        "dot_ball_pct": dot_ball_pct,
        "season_batting": season_batting.sort_values("season"),
        "dismissal_modes": dismissal_modes
    }

def get_batting_leaderboards(df_deliveries, min_balls=100):
    """Calculates top batting rankings."""
    batting_grp = df_deliveries.groupby("striker").agg(
        total_runs=("runs_off_bat", "sum"),
        balls_faced=("is_legal_ball", "sum"),
        fours=("is_four", "sum"),
        sixes=("is_six", "sum"),
        matches=("match_id", "nunique")
    ).reset_index()
    
    # Dismissals
    outs = df_deliveries[df_deliveries["player_dismissed"].notna()].groupby("player_dismissed")["match_id"].count().reset_index()
    outs.columns = ["striker", "dismissals"]
    
    batting_stats = pd.merge(batting_grp, outs, on="striker", how="left")
    batting_stats["dismissals"] = batting_stats["dismissals"].fillna(0).astype(int)
    
    batting_stats["batting_avg"] = batting_stats.apply(
        lambda r: round(r["total_runs"] / r["dismissals"], 2) if r["dismissals"] > 0 else round(float(r["total_runs"]), 2),
        axis=1
    )
    batting_stats["strike_rate"] = ((batting_stats["total_runs"] / batting_stats["balls_faced"]) * 100).round(2).fillna(0)
    
    # Highest scores per batsman
    match_batsman = df_deliveries.groupby(["striker", "match_id"])["runs_off_bat"].sum().reset_index()
    high_scores = match_batsman.groupby("striker")["runs_off_bat"].max().reset_index(name="highest_score")
    batting_stats = pd.merge(batting_stats, high_scores, on="striker", how="left")
    
    top_scorers = batting_stats.sort_values("total_runs", ascending=False).head(15)
    top_sixes = batting_stats.sort_values("sixes", ascending=False).head(15)
    top_fours = batting_stats.sort_values("fours", ascending=False).head(15)
    
    # Qualified for SR & Avg
    qualified = batting_stats[batting_stats["balls_faced"] >= min_balls]
    best_sr = qualified.sort_values("strike_rate", ascending=False).head(15)
    best_avg = qualified.sort_values("batting_avg", ascending=False).head(15)
    
    return {
        "all": batting_stats,
        "top_scorers": top_scorers,
        "top_sixes": top_sixes,
        "top_fours": top_fours,
        "best_sr": best_sr,
        "best_avg": best_avg
    }

def get_bowling_leaderboards(df_deliveries, min_balls=120):
    """Calculates top bowling rankings."""
    bowling_grp = df_deliveries.groupby("bowler").agg(
        wickets=("is_bowler_wicket", "sum"),
        balls_bowled=("is_legal_ball", "sum"),
        runs_conceded=("total_runs", lambda x: sum(x)),
        dot_balls=("is_dot", "sum"),
        matches=("match_id", "nunique")
    ).reset_index()
    
    bowling_grp["overs"] = (bowling_grp["balls_bowled"] / 6).round(1)
    bowling_grp["economy"] = ((bowling_grp["runs_conceded"] / (bowling_grp["balls_bowled"] / 6))).round(2).fillna(0)
    bowling_grp["bowling_sr"] = (bowling_grp["balls_bowled"] / bowling_grp["wickets"].replace(0, np.nan)).round(2).fillna(0)
    bowling_grp["dot_pct"] = ((bowling_grp["dot_balls"] / bowling_grp["balls_bowled"]) * 100).round(1).fillna(0)
    
    top_wickets = bowling_grp.sort_values("wickets", ascending=False).head(15)
    
    qualified = bowling_grp[bowling_grp["balls_bowled"] >= min_balls]
    best_economy = qualified.sort_values("economy", ascending=True).head(15)
    best_dot_pct = qualified.sort_values("dot_pct", ascending=False).head(15)
    
    # Best Match Bowling Figures
    match_bowl = df_deliveries.groupby(["bowler", "match_id"]).agg(
        w=("is_bowler_wicket", "sum"),
        r=("total_runs", "sum")
    ).reset_index()
    top_match_figures = match_bowl.sort_values(by=["w", "r"], ascending=[False, True]).head(10)
    
    return {
        "all": bowling_grp,
        "top_wickets": top_wickets,
        "best_economy": best_economy,
        "best_dot_pct": best_dot_pct,
        "top_match_figures": top_match_figures
    }

def get_toss_analysis_metrics(df_matches):
    """Calculates toss decision breakdown, toss-match win conversion, and advantage stats."""
    if len(df_matches) == 0:
        return {}
        
    total_matches = len(df_matches)
    toss_decisions = df_matches["toss_decision"].value_counts().reset_index()
    toss_decisions.columns = ["decision", "count"]
    
    # Toss winner is match winner
    toss_match_wins = int(df_matches["toss_match_winner"].sum())
    toss_match_win_pct = round((toss_match_wins / total_matches) * 100, 1)
    
    # Toss decision by season
    toss_by_season = df_matches.groupby(["season", "toss_decision"])["match_id"].count().reset_index()
    toss_by_season.columns = ["season", "toss_decision", "count"]
    
    # Toss win & bat win vs toss win & field win
    toss_bat = df_matches[df_matches["toss_decision"] == "bat"]
    toss_field = df_matches[df_matches["toss_decision"] == "field"]
    
    toss_bat_win_pct = round((toss_bat["toss_match_winner"].sum() / max(1, len(toss_bat))) * 100, 1)
    toss_field_win_pct = round((toss_field["toss_match_winner"].sum() / max(1, len(toss_field))) * 100, 1)
    
    return {
        "total_matches": total_matches,
        "toss_decisions": toss_decisions,
        "toss_match_wins": toss_match_wins,
        "toss_match_win_pct": toss_match_win_pct,
        "toss_by_season": toss_by_season,
        "toss_bat_count": len(toss_bat),
        "toss_bat_win_pct": toss_bat_win_pct,
        "toss_field_count": len(toss_field),
        "toss_field_win_pct": toss_field_win_pct
    }

def get_venue_analysis_metrics(df_matches, df_deliveries):
    """Calculates comprehensive stadium/venue metrics."""
    if len(df_matches) == 0:
        return pd.DataFrame()
        
    venue_matches = df_matches.groupby("venue").agg(
        matches_played=("match_id", "count"),
        bat_first_wins=("result_type", lambda x: (x == "Runs").sum()),
        chasing_wins=("result_type", lambda x: (x == "Wickets").sum())
    ).reset_index()
    
    venue_matches["bat_first_win_pct"] = ((venue_matches["bat_first_wins"] / venue_matches["matches_played"]) * 100).round(1)
    venue_matches["chasing_win_pct"] = ((venue_matches["chasing_wins"] / venue_matches["matches_played"]) * 100).round(1)
    
    # Inning 1 & Inning 2 Average Scores per venue
    if len(df_deliveries) > 0:
        match_venue_map = df_matches.set_index("match_id")["venue"].to_dict()
        deliv_with_venue = df_deliveries.copy()
        deliv_with_venue["venue"] = deliv_with_venue["match_id"].map(match_venue_map)
        
        inn1 = deliv_with_venue[deliv_with_venue["innings"] == 1].groupby(["venue", "match_id"])["total_runs"].sum().reset_index()
        inn1_avg = inn1.groupby("venue")["total_runs"].mean().round(1).reset_index(name="avg_1st_innings_score")
        
        inn2 = deliv_with_venue[deliv_with_venue["innings"] == 2].groupby(["venue", "match_id"])["total_runs"].sum().reset_index()
        inn2_avg = inn2.groupby("venue")["total_runs"].mean().round(1).reset_index(name="avg_2nd_innings_score")
        
        high_score = deliv_with_venue.groupby(["venue", "match_id", "innings"])["total_runs"].sum().reset_index()
        venue_high = high_score.groupby("venue")["total_runs"].max().reset_index(name="highest_score")
        
        venue_stats = pd.merge(venue_matches, inn1_avg, on="venue", how="left")
        venue_stats = pd.merge(venue_stats, inn2_avg, on="venue", how="left")
        venue_stats = pd.merge(venue_stats, venue_high, on="venue", how="left")
    else:
        venue_stats = venue_matches
        
    return venue_stats.sort_values("matches_played", ascending=False)
