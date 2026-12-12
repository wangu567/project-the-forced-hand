import streamlit as st

from forced_hand import load_watch, load_watch_updates

st.caption("Scored on 11 Dec 2026, BEFORE any outcome. Check every trigger and kill switch each Monday.")

df = load_watch()
show = st.pills("Show", ["Score 4-5", "Score 3", "Score 0-2"], selection_mode="multi",
                default=["Score 4-5", "Score 3", "Score 0-2"])
band = df["score"].map(lambda s: "Score 4-5" if s >= 4 else "Score 3" if s == 3 else "Score 0-2")
view = df[band.isin(show or [])]

st.dataframe(
    view,
    hide_index=True,
    column_config={
        "id": None,
        "candidate": st.column_config.TextColumn("Candidate", pinned=True, width="medium"),
        "forced_factor": "Forced factor",
        "reason_to_last": "Reason to last",
        "kill_switch": "Kill switch",
        "trigger": "Trigger / date",
        "priced": "Priced?",
        "instrument": "Instrument",
        "score": st.column_config.ProgressColumn("Score", min_value=0, max_value=5, format="%d/5"),
        "action": "Action",
    },
    alt="2027 forced-hand candidates with triggers, kill switches, scores and actions",
)

st.subheader("Updates log")
st.caption("Append-only. The sealed table above is never edited; changes are recorded here with their date.")
st.dataframe(
    load_watch_updates().sort_values("date", ascending=False),
    hide_index=True,
    column_config={
        "date": "Date", "id": st.column_config.NumberColumn("#", format="%d"), "item": "Item",
        "change": st.column_config.TextColumn("What changed", width="large"),
        "score": st.column_config.ProgressColumn("Score", min_value=0, max_value=5, format="%d/5"),
        "action": "Action",
    },
    alt="Dated updates to the 2027 watch list, newest first",
)

st.subheader("Key dates")
st.table(
    {
        "17-18 Dec 2026": "ECB, BoE, BoJ decisions (hikes priced = trap)",
        "End of Dec 2026": "Iran's oil revenue runs out (CNBC); peak pressure to escalate or deal",
        "Early Jan 2027": "New US Congress takes over (possible Iran escalation window)",
        "1 Jan 2027": "EU LNG terminal-services ban",
        "~10 Jan 2027": "China rare-earth suspension due to end",
        "15 Jan 2027": "EU oil price-cap reset",
        "29 Jan 2027": "JPMorgan GBI-EM phase-in starts (Philippines, Saudi)",
        "~Early Feb 2027": "World Gold Council Q4 report (central-bank buying)",
        "End Mar 2027": "OPEC+ capacity consultations",
        "30 Apr 2027": "MSCI Indonesia feedback closes",
        "Jun 2027": "OPEC+ 2027 targets; MSCI Indonesia decision by 30 Jun",
        "Any day": "First rate cut (A1), Hormuz news (B1), second Oracle junk rating, Turkish reserves",
    },
    border="horizontal",
    alt="Dated triggers for the 2027 watch list",
)
st.caption("Facts are from web searches on 11 Dec 2026; some sources conflicted (BoJ rate level, Turkish reserve dates, Hormuz status).")
