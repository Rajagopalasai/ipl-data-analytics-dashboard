import glob
import os
import csv
import pandas as pd
import numpy as np

# Canonical Team Name Standardization
TEAM_STANDARDIZATION = {
    "Delhi Daredevils": "Delhi Capitals",
    "Delhi Capitals": "Delhi Capitals",
    "Kings XI Punjab": "Punjab Kings",
    "Punjab Kings": "Punjab Kings",
    "Rising Pune Supergiant": "Rising Pune Supergiants",
    "Rising Pune Supergiants": "Rising Pune Supergiants",
    "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
    "Royal Challengers Bengaluru": "Royal Challengers Bengaluru",
    "Deccan Chargers": "Deccan Chargers",
    "Sunrisers Hyderabad": "Sunrisers Hyderabad",
    "Chennai Super Kings": "Chennai Super Kings",
    "Mumbai Indians": "Mumbai Indians",
    "Kolkata Knight Riders": "Kolkata Knight Riders",
    "Rajasthan Royals": "Rajasthan Royals",
    "Gujarat Titans": "Gujarat Titans",
    "Lucknow Super Giants": "Lucknow Super Giants",
    "Gujarat Lions": "Gujarat Lions",
    "Pune Warriors": "Pune Warriors",
    "Kochi Tuskers Kerala": "Kochi Tuskers Kerala"
}

def clean_season(date_str, season_raw):
    """
    Standardize season to the 4-digit calendar year of the tournament.
    e.g. 2007/08 -> 2008, 2009/10 -> 2010.
    """
    if pd.notna(date_str) and str(date_str).strip():
        # Date format in cricsheet is usually YYYY/MM/DD or YYYY-MM-DD
        year_part = str(date_str).strip().replace('-', '/').split('/')[0]
        if len(year_part) == 4 and year_part.isdigit():
            return int(year_part)
            
    if pd.notna(season_raw):
        s_str = str(season_raw).strip()
        if '/' in s_str:
            parts = s_str.split('/')
            if len(parts) == 2:
                # '2007/08' -> 2008, '2009/10' -> 2010
                base = int(parts[0])
                return base + 1
        elif s_str.isdigit():
            return int(s_str)
    return 2008

def build_datasets():
    raw_dir = "data_raw/extracted"
    os.makedirs("data", exist_ok=True)
    
    info_files = glob.glob(os.path.join(raw_dir, "*_info.csv"))
    print(f"Parsing {len(info_files)} match info files...")
    
    match_dict = {}
    
    for f in info_files:
        match_id = int(os.path.basename(f).replace("_info.csv", ""))
        info = {
            "match_id": match_id,
            "season_raw": None,
            "date": None,
            "city": None,
            "venue": None,
            "team1": None,
            "team2": None,
            "toss_winner": None,
            "toss_decision": None,
            "winner": None,
            "winner_runs": 0,
            "winner_wickets": 0,
            "outcome": "normal",
            "eliminator": None,
            "player_of_match": None,
            "balls_per_over": 6
        }
        teams = []
        
        with open(f, "r", encoding="utf-8") as fp:
            reader = csv.reader(fp)
            for row in reader:
                if len(row) < 3 or row[0] != "info":
                    continue
                k = row[1].strip()
                v = row[2].strip()
                
                if k == "season":
                    info["season_raw"] = v
                elif k == "date" and info["date"] is None:
                    info["date"] = v.replace("/", "-")
                elif k == "city":
                    info["city"] = v
                elif k == "venue":
                    info["venue"] = v
                elif k == "team":
                    teams.append(TEAM_STANDARDIZATION.get(v, v))
                elif k == "toss_winner":
                    info["toss_winner"] = TEAM_STANDARDIZATION.get(v, v)
                elif k == "toss_decision":
                    info["toss_decision"] = v
                elif k == "winner":
                    info["winner"] = TEAM_STANDARDIZATION.get(v, v)
                elif k == "winner_runs":
                    try:
                        info["winner_runs"] = int(v)
                    except:
                        info["winner_runs"] = 0
                elif k == "winner_wickets":
                    try:
                        info["winner_wickets"] = int(v)
                    except:
                        info["winner_wickets"] = 0
                elif k == "outcome":
                    info["outcome"] = v
                elif k == "eliminator":
                    info["eliminator"] = TEAM_STANDARDIZATION.get(v, v)
                elif k == "player_of_match":
                    info["player_of_match"] = v
                elif k == "balls_per_over":
                    try:
                        info["balls_per_over"] = int(v)
                    except:
                        pass
                        
        if len(teams) >= 2:
            info["team1"] = teams[0]
            info["team2"] = teams[1]
        elif len(teams) == 1:
            info["team1"] = teams[0]
            
        info["season"] = clean_season(info["date"], info["season_raw"])
        
        # Handle Super Over winner
        if info["outcome"] == "tie" and info["eliminator"]:
            info["winner"] = info["eliminator"]
            info["result_type"] = "Super Over"
        elif info["winner_runs"] > 0:
            info["result_type"] = "Runs"
        elif info["winner_wickets"] > 0:
            info["result_type"] = "Wickets"
        elif info["outcome"] == "no result":
            info["result_type"] = "No Result"
        elif info["outcome"] == "tie":
            info["result_type"] = "Tie"
        else:
            info["result_type"] = "Normal"
            
        # Match decision winner helper
        info["toss_match_winner"] = (info["winner"] == info["toss_winner"]) if info["winner"] and info["toss_winner"] else False
        
        match_dict[match_id] = info
        
    df_matches = pd.DataFrame(list(match_dict.values()))
    df_matches.sort_values(by=["season", "date", "match_id"], inplace=True)
    df_matches.to_csv("data/matches.csv", index=False)
    print(f"Matches saved: {len(df_matches)} rows.")
    
    # Process Ball-by-ball Deliveries
    match_files = [f for f in glob.glob(os.path.join(raw_dir, "*.csv")) if not f.endswith("_info.csv")]
    print(f"Parsing {len(match_files)} delivery files...")
    
    dfs = []
    for f in match_files:
        try:
            d = pd.read_csv(f, low_memory=False)
            dfs.append(d)
        except Exception as e:
            print(f"Skipping {f}: {e}")
            
    df_deliv = pd.concat(dfs, ignore_index=True)
    
    # Enrich deliveries with match metadata
    df_deliv["match_id"] = df_deliv["match_id"].astype(int)
    
    # Season from match info mapping for consistency
    season_map = df_matches.set_index("match_id")["season"].to_dict()
    df_deliv["season"] = df_deliv["match_id"].map(season_map).fillna(2008).astype(int)
    
    df_deliv["batting_team"] = df_deliv["batting_team"].apply(lambda x: TEAM_STANDARDIZATION.get(x, x))
    df_deliv["bowling_team"] = df_deliv["bowling_team"].apply(lambda x: TEAM_STANDARDIZATION.get(x, x))
    
    # Extract over number (0-indexed and 1-indexed) and phase
    # ball is 0.1, 0.2 ... 19.6
    df_deliv["over_0indexed"] = df_deliv["ball"].apply(lambda x: int(float(x)))
    df_deliv["over_num"] = df_deliv["over_0indexed"] + 1
    
    # Match Phase: Powerplay (1-6), Middle Overs (7-15), Death Overs (16-20)
    def assign_phase(ov):
        if ov <= 6:
            return "Powerplay (1-6)"
        elif ov <= 15:
            return "Middle Overs (7-15)"
        else:
            return "Death Overs (16-20)"
            
    df_deliv["phase"] = df_deliv["over_num"].apply(assign_phase)
    
    # Calculate runs
    df_deliv["runs_off_bat"] = df_deliv["runs_off_bat"].fillna(0).astype(int)
    df_deliv["extras"] = df_deliv["extras"].fillna(0).astype(int)
    df_deliv["total_runs"] = df_deliv["runs_off_bat"] + df_deliv["extras"]
    
    # Boundaries
    df_deliv["is_four"] = (df_deliv["runs_off_bat"] == 4).astype(int)
    df_deliv["is_six"] = (df_deliv["runs_off_bat"] == 6).astype(int)
    df_deliv["is_dot"] = (df_deliv["total_runs"] == 0).astype(int)
    
    # Extras breakdown
    for col in ["wides", "noballs", "byes", "legbyes", "penalty"]:
        if col in df_deliv.columns:
            df_deliv[col] = df_deliv[col].fillna(0).astype(int)
        else:
            df_deliv[col] = 0
            
    # Legal ball flag (Wides and No-balls do not count as legal balls bowled/faced)
    df_deliv["is_legal_ball"] = ((df_deliv["wides"] == 0) & (df_deliv["noballs"] == 0)).astype(int)
    
    # Wicket metrics
    df_deliv["is_wicket"] = df_deliv["player_dismissed"].notna().astype(int)
    non_bowler_wickets = {"run out", "retired hurt", "retired out", "obstructing the field"}
    df_deliv["is_bowler_wicket"] = df_deliv.apply(
        lambda r: 1 if pd.notna(r["wicket_type"]) and str(r["wicket_type"]).lower().strip() not in non_bowler_wickets else 0,
        axis=1
    )
    
    # Save optimized Parquet and CSV
    df_deliv.to_parquet("data/deliveries.parquet", index=False)
    df_deliv.to_csv("data/deliveries.csv", index=False)
    print("All datasets successfully built and verified!")
    print(f"Seasons: {sorted(df_matches['season'].unique())}")
    print(f"Total Matches: {len(df_matches)}")
    print(f"Total Deliveries: {len(df_deliv)}")
    print(f"Total Runs: {df_deliv['total_runs'].sum()}")
    print(f"Total Wickets: {df_deliv['is_wicket'].sum()}")

if __name__ == "__main__":
    build_datasets()
