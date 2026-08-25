import sys, os
sys.path.insert(0, os.path.abspath('.'))

from src.data_loader import load_raw_data, get_filter_options, filter_dataset
from src.metrics import (
    compute_overview_kpis, get_matches_by_season, get_wins_by_team,
    get_runs_and_wickets_by_season, get_team_profile, get_player_profile,
    get_batting_leaderboards, get_bowling_leaderboards, get_toss_analysis_metrics,
    get_venue_analysis_metrics
)
from src.components.charts import (
    plot_matches_by_season, plot_wins_by_team, plot_runs_and_wickets_trend,
    plot_team_season_trend, plot_team_runs_comparison, plot_head_to_head,
    plot_strike_rate_vs_runs, plot_economy_vs_wickets, plot_boundary_distribution,
    plot_toss_decision_donut, plot_toss_by_season, plot_venue_analysis
)

def test_all():
    print("Testing full data load...")
    df_m, df_d = load_raw_data()
    
    print("Testing Overview...")
    kpi = compute_overview_kpis(df_m, df_d)
    f1 = plot_matches_by_season(get_matches_by_season(df_m))
    f2 = plot_wins_by_team(get_wins_by_team(df_m))
    f3 = plot_runs_and_wickets_trend(get_runs_and_wickets_by_season(df_d))
    f1.to_json()
    f2.to_json()
    f3.to_json()
    
    print("Testing Team Analysis...")
    for team in ["Chennai Super Kings", "Mumbai Indians", "Royal Challengers Bengaluru"]:
        prof = get_team_profile(df_m, df_d, team)
        f4 = plot_team_season_trend(prof["season_performance"], team)
        f5 = plot_team_runs_comparison(prof["runs_comparison"], team)
        f6 = plot_head_to_head(prof["head_to_head"], team)
        f4.to_json()
        f5.to_json()
        f6.to_json()
        
    print("Testing Batting & Bowling...")
    bat = get_batting_leaderboards(df_d)
    bowl = get_bowling_leaderboards(df_d)
    f7 = plot_strike_rate_vs_runs(bat["all"], min_balls=100)
    f8 = plot_economy_vs_wickets(bowl["all"], min_balls=120)
    f9 = plot_boundary_distribution(df_d)
    f7.to_json()
    f8.to_json()
    f9.to_json()
    
    print("Testing Toss & Venue...")
    toss = get_toss_analysis_metrics(df_m)
    f10 = plot_toss_decision_donut(toss)
    f11 = plot_toss_by_season(toss["toss_by_season"])
    ven = get_venue_analysis_metrics(df_m, df_d)
    f12 = plot_venue_analysis(ven)
    f10.to_json()
    f11.to_json()
    f12.to_json()
    
    print("ALL CHARTS & METRICS EXPORTED TO JSON PERFECTLY WITH ZERO ERRORS!")

if __name__ == "__main__":
    test_all()
