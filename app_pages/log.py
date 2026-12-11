import pandas as pd
import streamlit as st

from forced_hand import LOG_COLUMNS, check_seal, now_utc, seal

st.caption(
    "This app does not store anything between visits. Download your log after each session "
    "and upload it next time. Only the outcome columns can be edited; changing a sealed field breaks its fingerprint."
)

up = st.file_uploader("Continue an earlier log (CSV)", type="csv")
if up is not None and st.session_state.get("loaded_file") != up.file_id:
    old = pd.read_csv(up, dtype=str).fillna("")
    missing = [c for c in LOG_COLUMNS if c not in old.columns]
    if missing:
        st.error(f"That file is missing columns: {', '.join(missing)}", title="Not a Forced Hand log")
    else:
        st.session_state.log = old[LOG_COLUMNS]
        st.session_state.loaded_file = up.file_id
        st.rerun()

log: pd.DataFrame = st.session_state.log
if log.empty:
    st.info("No sealed calls yet. Score one on 'Score a candidate'.", icon=":material/inbox:")
    st.stop()

unsealed = log["seal_hash"].fillna("") == ""
if unsealed.any():
    with st.container(border=True):
        st.warning(f"{int(unsealed.sum())} row(s) have no seal (e.g. pasted from the AI scout). "
                   "Re-score them yourself first, then seal them.", title="Unsealed rows", icon=":material/lock_open:")
        if st.button("Seal unsealed rows now", icon=":material/lock:"):
            log = log.copy()
            for i in log.index[unsealed]:
                log.loc[i, "sealed_utc"] = now_utc()
                log.loc[i, "seal_hash"] = seal(log.loc[i].to_dict())
            st.session_state.log = log
            st.rerun()

edited = st.data_editor(
    log,
    key="log_editor",
    hide_index=True,
    disabled=[c for c in LOG_COLUMNS if c not in ("outcome", "outcome_date", "outcome_note")],
    column_config={
        "outcome": st.column_config.SelectboxColumn(
            "Outcome", options=["", "Worked", "Failed", "Flat", "Kill switch hit", "Never triggered"]
        ),
        "outcome_date": st.column_config.TextColumn("Outcome date", help="YYYY-MM-DD"),
        "outcome_note": st.column_config.TextColumn("What happened"),
        "candidate": st.column_config.TextColumn("Candidate", pinned=True),
    },
    alt="Sealed forced-hand calls with editable outcome columns",
)
st.session_state.log = edited

seals_ok = edited.apply(check_seal, axis=1)
done = edited[edited["outcome"].fillna("") != ""]
c1, c2, c3 = st.columns(3)
c1.metric("Sealed calls", len(edited))
c2.metric("With an outcome", len(done))
c3.metric("Seals intact", f"{int(seals_ok.sum())}/{len(edited)}")
if not seals_ok.all():
    st.error("Some rows were changed after sealing. Treat them as unsealed.", title="Broken seal", icon=":material/lock_open:")

if len(done) >= 5:
    st.subheader("Do high scores beat low scores?")
    done = done.assign(high=done["score"].astype(int) >= 4, worked=done["outcome"] == "Worked")
    summary = done.groupby("high")["worked"].agg(["count", "mean"]).rename(
        index={True: "Score 4-5", False: "Score 0-3"}, columns={"count": "Calls", "mean": "Worked share"})
    st.dataframe(summary, column_config={"Worked share": st.column_config.NumberColumn(format="percent")},
                 alt="Share of calls that worked, high versus low scores")
    st.caption("A handful of calls proves nothing. Judge after 20+ outcomes.")

st.download_button("Download my log (CSV)", edited.to_csv(index=False), "forced_hand_log.csv", "text/csv",
                   icon=":material/download:", type="primary")
