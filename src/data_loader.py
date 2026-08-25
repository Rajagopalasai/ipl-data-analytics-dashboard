import os
import pandas as pd
import streamlit as st

@st.cache_data(show_spinner=False)
def load_raw_data():
    """Loads matches and deliveries datasets with caching."""
    matches_path = "data/matches.csv"
    parquet_path = "data/deliveries.parquet"
    csv_deliv_path = "data/deliveries.csv"
    
    if not os.path.exists(matches_path):
        raise FileNotFoundError(f"Matches dataset not found at {matches_path}. Run process_data.py first.")
        
    df_matches = pd.read_csv(matches_path)
    
    # Ensure numeric columns in matches
    df_matches["season"] = df_matches["season"].astype(int)
    df_matches["match_id"] = df_matches["match_id"].astype(int)
    df_matches["winner_runs"] = df_matches["winner_runs"].fillna(0).astype(int)
    df_matches["winner_wickets"] = df_matches["winner_wickets"].fillna(0).astype(int)
    
    if os.path.exists(parquet_path):
        df_deliveries = pd.read_parquet(parquet_path)
    elif os.path.exists(csv_deliv_path):
        df_deliveries = pd.read_csv(csv_deliv_path, low_memory=False)
    else:
        raise FileNotFoundError(f"Deliveries dataset not found at {parquet_path} or {csv_deliv_path}")
        
    # Ensure proper types in deliveries
    df_deliveries["season"] = df_deliveries["season"].astype(int)
    df_deliveries["match_id"] = df_deliveries["match_id"].astype(int)
    df_deliveries["innings"] = df_deliveries["innings"].astype(int)
    df_deliveries["runs_off_bat"] = df_deliveries["runs_off_bat"].fillna(0).astype(int)
    df_deliveries["extras"] = df_deliveries["extras"].fillna(0).astype(int)
    df_deliveries["total_runs"] = df_deliveries["total_runs"].fillna(0).astype(int)
    df_deliveries["is_bowler_wicket"] = df_deliveries["is_bowler_wicket"].fillna(0).astype(int)
    df_deliveries["is_wicket"] = df_deliveries["is_wicket"].fillna(0).astype(int)
    df_deliveries["is_legal_ball"] = df_deliveries["is_legal_ball"].fillna(1).astype(int)
    df_deliveries["is_four"] = df_deliveries["is_four"].fillna(0).astype(int)
    df_deliveries["is_six"] = df_deliveries["is_six"].fillna(0).astype(int)
    df_deliveries["is_dot"] = df_deliveries["is_dot"].fillna(0).astype(int)
    
    return df_matches, df_deliveries

def get_filter_options(df_matches, df_deliveries):
    """Extracts sorted distinct lists for filter selectors."""
    seasons = sorted(df_matches["season"].unique().tolist())
    
    # Teams
    teams1 = df_matches["team1"].dropna().unique()
    teams2 = df_matches["team2"].dropna().unique()
    teams = sorted(list(set(teams1).union(set(teams2))))
    
    # Venues
    venues = sorted(df_matches["venue"].dropna().unique().tolist())
    
    # Players (batsmen + bowlers)
    batsmen = df_deliveries["striker"].dropna().unique()
    bowlers = df_deliveries["bowler"].dropna().unique()
    players = sorted(list(set(batsmen).union(set(bowlers))))
    
    return {
        "seasons": seasons,
        "teams": teams,
        "venues": venues,
        "players": players,
        "toss_decisions": ["All", "bat", "field"],
        "match_results": ["All", "Runs", "Wickets", "Super Over", "Tie", "No Result"]
    }

def filter_dataset(df_matches, df_deliveries, selected_seasons=None, selected_team="All", 
                   selected_venue="All", selected_toss_dec="All", selected_result="All"):
    """Applies global filters to both matches and deliveries dataframes."""
    m_filtered = df_matches.copy()
    
    if selected_seasons and len(selected_seasons) > 0:
        m_filtered = m_filtered[m_filtered["season"].isin(selected_seasons)]
        
    if selected_team != "All":
        m_filtered = m_filtered[(m_filtered["team1"] == selected_team) | (m_filtered["team2"] == selected_team)]
        
    if selected_venue != "All":
        m_filtered = m_filtered[m_filtered["venue"] == selected_venue]
        
    if selected_toss_dec != "All":
        m_filtered = m_filtered[m_filtered["toss_decision"] == selected_toss_dec]
        
    if selected_result != "All":
        m_filtered = m_filtered[m_filtered["result_type"] == selected_result]
        
    filtered_match_ids = set(m_filtered["match_id"])
    d_filtered = df_deliveries[df_deliveries["match_id"].isin(filtered_match_ids)].copy()
    
    return m_filtered, d_filtered
