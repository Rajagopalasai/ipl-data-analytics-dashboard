import streamlit as st

def render_sidebar_filters(filter_options):
    """
    Renders rich interactive sidebar filters.
    Returns a dictionary of current active filter values.
    """
    st.sidebar.markdown("### 🎛️ Filter Controls")
    
    # Reset Filters Button
    if st.sidebar.button("🔄 Reset All Filters", use_container_width=True):
        st.session_state["sel_seasons"] = filter_options["seasons"]
        st.session_state["sel_team"] = "All"
        st.session_state["sel_venue"] = "All"
        st.session_state["sel_toss_dec"] = "All"
        st.session_state["sel_result"] = "All"
        st.session_state["sel_player"] = "Virat Kohli"
        st.rerun()

    # Season Filter
    all_seasons = filter_options["seasons"]
    selected_seasons = st.sidebar.multiselect(
        "📅 Select Season(s)",
        options=all_seasons,
        default=st.session_state.get("sel_seasons", all_seasons),
        help="Select one or more seasons to filter the entire dashboard data."
    )
    st.session_state["sel_seasons"] = selected_seasons

    # Team Filter
    all_teams = ["All"] + filter_options["teams"]
    current_team = st.session_state.get("sel_team", "All")
    team_idx = all_teams.index(current_team) if current_team in all_teams else 0
    selected_team = st.sidebar.selectbox(
        "🛡️ Select Team",
        options=all_teams,
        index=team_idx
    )
    st.session_state["sel_team"] = selected_team

    # Venue Filter
    all_venues = ["All"] + filter_options["venues"]
    current_venue = st.session_state.get("sel_venue", "All")
    venue_idx = all_venues.index(current_venue) if current_venue in all_venues else 0
    selected_venue = st.sidebar.selectbox(
        "🏟️ Select Venue / Stadium",
        options=all_venues,
        index=venue_idx
    )
    st.session_state["sel_venue"] = selected_venue

    # Toss Decision Filter
    selected_toss = st.sidebar.selectbox(
        "🪙 Toss Decision",
        options=filter_options["toss_decisions"],
        index=filter_options["toss_decisions"].index(st.session_state.get("sel_toss_dec", "All"))
    )
    st.session_state["sel_toss_dec"] = selected_toss

    # Match Result Filter
    selected_result = st.sidebar.selectbox(
        "🏆 Match Result Type",
        options=filter_options["match_results"],
        index=filter_options["match_results"].index(st.session_state.get("sel_result", "All"))
    )
    st.session_state["sel_result"] = selected_result

    st.sidebar.markdown("---")
    st.sidebar.markdown("""
    <div style="font-size: 0.8rem; color: #64748b; line-height: 1.4;">
        <b>Dataset:</b> IPL Historical Data (2008–2026)<br>
        <b>Scope:</b> 1,200+ Matches & 590K+ Deliveries
    </div>
    """, unsafe_allow_html=True)

    return {
        "seasons": selected_seasons,
        "team": selected_team,
        "venue": selected_venue,
        "toss_decision": selected_toss,
        "match_result": selected_result
    }
