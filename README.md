# 🏏 IPL Cricket Analytics Hub & Data Intelligence Dashboard

A modern, high-performance, and interactive **Indian Premier League (IPL) Data Analysis Dashboard** built using **Streamlit**, **Plotly**, and **Pandas**. 

Designed as a **portfolio-grade data analytics project**, this application models ball-by-ball and match-level records from 2008 through the latest seasons (1,240+ matches, 590,000+ deliveries) to deliver tactical cricket intelligence, franchise diagnostics, player performance metrics, and advanced hypothesis testing.

---

## 🌟 Key Features & Architecture

```
Ipl dashboard/
├── app.py                      # Main Streamlit dashboard orchestrator
├── data/
│   ├── matches.csv             # Standardized match-level dataset (1,243 rows)
│   ├── deliveries.parquet      # High-speed compressed ball-by-ball dataset (591K rows)
│   └── deliveries.csv          # Standard CSV ball-by-ball dataset
├── scripts/
│   └── process_data.py         # Automated extraction, cleaning, and standardization pipeline
├── src/
│   ├── data_loader.py          # Cached data loading, indexing, and multi-criteria filters
│   ├── metrics.py              # Pure cricket analytics and statistical calculation engine
│   ├── theme.py                # Dark IPL sports theme, custom CSS, franchise colors & Plotly layouts
│   ├── components/
│   │   ├── kpi_cards.py        # Glassmorphic KPI cards and analytical callout boxes
│   │   ├── charts.py           # Reusable Plotly chart builders with sports styling
│   │   └── filters.py          # Interactive multi-criteria sidebar filters with state persistence
│   └── views/
│       ├── overview.py         # 1. Macro tournament milestones & season trends
│       ├── team_analysis.py    # 2. Franchise performance, win rates & head-to-head records
│       ├── player_analysis.py  # 3. Individual batsman/bowler diagnostics & hall-of-fame leaderboards
│       ├── batting_analysis.py # 4. Boundary distributions, strike rate vs volume quadrants
│       ├── bowling_analysis.py # 5. Economy rates, dot-ball mastery & best match figures
│       ├── toss_analysis.py    # 6. Toss decisions, win conversions & bias testing
│       ├── venue_analysis.py   # 7. Stadium pitch dynamics & 1st vs 2nd innings totals
│       └── advanced_insights.py# 8. Chasing evolution, phase scoring & batsman consistency index
├── requirements.txt            # Python dependencies
└── README.md                   # Project documentation
```

---

## 📊 Dashboard Sections Breakdown

### 1. 📊 Tournament Overview
- **KPI Metrics:** Total matches, IPL editions, active franchises, total runs, wickets fallen, registered players, all-time highest score, and most successful franchise.
- **Visuals:** Matches per season bar chart, all-time wins by franchise with official team colors, and dual-axis season scoring & wicket trends.

### 2. 🛡️ Team Analysis
- **Franchise Selector:** Deep dive into any team's historical record (win %, average score, average wickets lost, peak total, lowest total, season trends).

### 3. ⚔️ Team Comparison & Head-to-Head Battle
- **Direct Head-to-Head Record:** Direct clash wins, win distribution bar & donut charts, and margin breakdown.
- **Rivalry Presets:** 1-click comparisons for legendary IPL derbies (*El Clásico CSK vs MI, Southern Derby CSK vs RCB, Royal Derby RCB vs KKR, Metro Clash MI vs KKR, Desert Clash RR vs SRH*).
- **Side-by-Side Overall Profile:** Compare chasing win %, defending win %, boundary counts, average scores, and wickets taken.
- **Rivalry Top Performers:** Top batsmen and bowlers in matches exclusively between the two selected franchises.
- **Complete Clash History:** Chronological log of all matches between the two franchises with victory margins and Player of the Match awards.

### 3. 👤 Player Analysis
- **Player Search & Profile:** Instant stats for any batsman or bowler in IPL history.
- **Batting Metrics:** Total runs, batting average, strike rate, highest score (with 50s/100s breakdown), balls faced, 4s, and 6s.
- **Bowling Metrics:** Wickets taken, economy rate, bowling strike rate, best bowling figures in an innings, overs bowled, and dot-ball percentage.
- **Visuals:** Season-by-season run & strike rate evolution, dismissal type breakdown donut chart, and Hall of Fame leaderboards (Orange Cap, Purple Cap, Most Sixes, Best Economy).

### 4. 🏏 Batting Analysis
- **Boundary Distribution:** Donut visualization showing % of runs from 4s, 6s, running between the wickets, and extras.
- **Quadrant Analysis:** Interactive scatter plot of Batting Strike Rate vs Total Runs (with customizable minimum balls slider and median benchmark lines).
- **Innings Records:** Table of all-time highest individual innings scores with strike rates and boundary counts.

### 5. 🎯 Bowling Analysis
- **Dot-Ball Mastery:** Top bowlers by dot-ball percentage.
- **Quadrant Analysis:** Economy Rate vs Total Wickets scatter plot with customizable minimum overs filter.
- **Hall of Fame Figures:** Single-match best bowling performances with overs, runs conceded, and dot-ball tallies.

### 6. 🪙 Toss Analysis
- **Toss Decision Breakdown:** Overall and season-by-season trends in electing to bat vs field.
- **Toss Conversion Rate:** Quantification of whether winning the coin toss translates to match victory.
- **Franchise Toss Strategies:** Team-by-team conversion rates when winning the toss.

### 7. 🏟️ Venue Analysis
- **Stadium Profiles:** Matches hosted, average 1st and 2nd innings totals, highest innings score, and ground-specific defending vs chasing win percentages.
- **Dominant Teams:** Automatic identification of which franchise has the highest win rate at each specific ground.

### 8. 🧠 Advanced Analytical Insights
- **Toss Advantage Hypothesis:** Statistical analysis comparing toss winners vs match winners.
- **Chasing Evolution:** Visualizing the shift from batting first in early seasons to heavy chasing dominance in modern T20 cricket.
- **Best Chasing Franchises:** Ranking teams with the highest win rates when batting second.
- **Phase Scoring Acceleration:** Run rate evolution across the Powerplay (Overs 1–6), Middle Overs (Overs 7–15), and Death Overs (Overs 16–20).
- **Batsman Consistency Index:** Weighted scoring model capturing average runs per innings alongside 30+ score conversion frequency.
- **Franchise Dynasties:** Breakdown of title eras (Inaugural, Middle, Expansion, and Modern 10-Team eras).

---

## 🔍 Key Analytical Findings

1. **The Toss Reality:** Winning the coin toss provides only a modest **~51–52% win probability**, confirming that match execution far outweighs toss luck over large sample sizes.
2. **The Chasing Revolution:** Modern IPL teams elect to **Field First** in over **65%** of matches, with chasing win percentages regularly exceeding **54%** at dew-affected grounds like Wankhede and Eden Gardens.
3. **Scoring Explosion:** Overall tournament run rates have grown from **~7.8 RPO in 2008** to over **9.2+ RPO in modern seasons**, driven by aggressive Powerplay tactics and Death Overs acceleration surpassing **11.5 RPO**.
4. **Boundary Dominance:** Over **62% of all off-bat runs** in the IPL come solely from boundaries (fours and sixes).
5. **Franchise Dynasties:** Mumbai Indians and Chennai Super Kings have historically maintained the highest win rates (>56%), with KKR, RR, and SRH dominating distinct multi-year cycles.

---

## 🚀 Getting Started & Installation

### Prerequisites
- Python 3.9+

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Data Pipeline (Optional if pre-built)
```bash
python scripts/process_data.py
```

### 3. Launch the Streamlit Dashboard
```bash
streamlit run app.py
```

Open your browser at `http://localhost:8501`.

---

## 🛠️ Data Processing & Integrity

- **Standardization:** Franchise renamings (`Delhi Daredevils` $\rightarrow$ `Delhi Capitals`, `Kings XI Punjab` $\rightarrow$ `Punjab Kings`, `Royal Challengers Bangalore` $\rightarrow$ `Royal Challengers Bengaluru`) are harmonized while preserving historical legacy teams.
- **Calculated Accuracy:** Batting averages accurately account for not-out innings. Bowling economy rates are computed strictly on legal deliveries. Non-bowler dismissals (run outs, retired out) are isolated from bowler wicket statistics.
- **No Fabricated Data:** All numbers, percentages, and charts are derived directly from the underlying 591,464 ball records.
