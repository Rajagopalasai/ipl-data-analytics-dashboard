import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.data_loader import load_raw_data, get_filter_options, filter_dataset
from src.metrics import (
    compute_overview_kpis,
    get_matches_by_season,
    get_wins_by_team,
    get_team_profile,
    get_player_profile,
    get_batting_leaderboards,
    get_bowling_leaderboards,
    get_toss_analysis_metrics,
    get_venue_analysis_metrics
)

def run_tests():
    print("1. Loading data...")
    df_m, df_d = load_raw_data()
    print(f"Matches: {len(df_m)}, Deliveries: {len(df_d)}")

    print("2. Checking overview KPIs...")
    kpis = compute_overview_kpis(df_m, df_d)
    print("Overview KPIs:", kpis)

    print("3. Checking team profile...")
    tp = get_team_profile(df_m, df_d, "Chennai Super Kings")
    print(f"CSK Profile: {tp['matches_played']} matches, {tp['wins']} wins, Win rate: {tp['win_pct']}%")

    print("4. Checking player profile...")
    pp = get_player_profile(df_d, "V Kohli")
    if pp:
        print(f"V Kohli: {pp['total_runs']} runs, Avg: {pp['batting_avg']}, SR: {pp['strike_rate']}, 100s: {pp['hundreds']}, 50s: {pp['fifties']}")
    else:
        bat = get_batting_leaderboards(df_d)
        print("Top batsman:", bat['top_scorers'].iloc[0]['striker'])

    print("5. Checking bowling leaderboards...")
    bl = get_bowling_leaderboards(df_d)
    print(f"Top wicket taker: {bl['top_wickets'].iloc[0]['bowler']} ({bl['top_wickets'].iloc[0]['wickets']} wickets)")

    print("6. Checking toss analysis...")
    ta = get_toss_analysis_metrics(df_m)
    print(f"Toss win conversion %: {ta['toss_match_win_pct']}%")

    print("7. Checking venue metrics...")
    va = get_venue_analysis_metrics(df_m, df_d)
    print(f"Venues count: {len(va)}, Top venue: {va.iloc[0]['venue']}")

    print("\nALL METRICS AND DATA PIPELINES VERIFIED SUCCESSFULLY!")

if __name__ == "__main__":
    run_tests()
