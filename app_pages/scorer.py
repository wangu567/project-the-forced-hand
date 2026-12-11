import pandas as pd
import streamlit as st

from forced_hand import TESTED_RULES, Assessment, now_utc, seal, verdict

st.caption("Fill this in BEFORE you know the outcome. Sealing stamps the time and a fingerprint of your answers.")

left, right = st.columns([3, 2], gap="large")

with left:
    with st.container(border=True):
        st.subheader("The idea", divider="gray")
        candidate = st.text_input("Candidate", placeholder="e.g. Oil: Hormuz flows cut again")
        c1, c2 = st.columns(2)
        market = c1.text_input("Market / instrument", placeholder="e.g. Brent")
        direction = c2.segmented_control("Direction of the forced flow", ["Up", "Down", "Unclear"], default="Up")
        forced_actor = st.text_input("Who is forced?", placeholder="e.g. Refiners replacing lost Gulf barrels")
        reason = st.text_input("Why will it last for weeks?", placeholder="e.g. Exports below 10% of normal, no fix in sight")
        kill = st.text_input("Kill switch: what would end it?", placeholder="e.g. Transit back to normal; stock releases")
        trigger = st.text_input("Trigger / date", placeholder="e.g. 11 Mar 2027 IEA meeting")

    with st.container(border=True):
        st.subheader("The checklist", divider="gray")
        q1 = st.checkbox("1. A named actor (not 'the market')")
        q2 = st.checkbox("2. They MUST trade whatever the price (margin, mandate, physical need, policy)")
        q3 = st.checkbox("3. Ongoing for weeks, not a one-off")
        q4 = st.checkbox("4. Mostly unpriced")
        q5 = st.checkbox("5. Visible in time, before most of the move")
        priced = st.slider("How much is already priced in? (%)", 0, 100, 30, step=5)
        can_change = st.toggle("Could the rule behind it be changed soon? (tariff, index rule, mandate)")
        tested = st.selectbox("Tested rule that covers it", TESTED_RULES)
        with st.expander("Model inputs (optional)"):
            f = st.slider("F: size of the forced flow (1 small - 5 huge)", 1, 5, 3)
            d = st.slider("D: depth of the market (1 thin - 5 very deep)", 1, 5, 3)

a = Assessment(q1, q2, q3, q4, q5, bool(kill.strip()), priced, can_change, tested, f, d)
label, why, kind = verdict(a)

with right:
    with st.container(border=True):
        st.subheader("Verdict", divider="gray")
        m1, m2, m3 = st.columns(3)
        m1.metric("Checklist", f"{a.score}/5")
        m2.metric("Forced factor", "Yes" if a.forced_factor else "No")
        m3.metric("Reason to last", "Yes" if a.reason_to_last else "No")
        st.metric("Pressure F×(1−π)/D", a.pressure, help="Relative only: compare ideas with each other, not to price targets.")
        getattr(st, kind)(why, title=label)
        if a.ongoing and not kill.strip():
            st.caption(":material/info: Name a kill switch to pass part 2.")

        if st.button("Seal into my log", icon=":material/lock:", type="primary", width="stretch",
                     disabled=not candidate.strip()):
            row = {
                "sealed_utc": now_utc(), "candidate": candidate, "market": market, "direction": direction or "",
                "forced_actor": forced_actor, "reason_to_last": reason, "kill_switch": kill, "trigger": trigger,
                "priced_pct": priced, "q_named_actor": q1, "q_must_trade": q2, "q_ongoing": q3,
                "q_unpriced": q4, "q_visible": q5, "rule_can_change": can_change, "tested_rule": tested,
                "score": a.score, "pressure": a.pressure, "verdict": label,
            }
            row = {k: str(v) for k, v in row.items()}
            row["seal_hash"] = seal(row)
            row.update({"outcome": "", "outcome_date": "", "outcome_note": ""})
            st.session_state.log = pd.concat([st.session_state.log, pd.DataFrame([row])], ignore_index=True)
            st.success(f"Sealed at {row['sealed_utc']} · fingerprint {row['seal_hash']}. Download it on 'My sealed log'.",
                       icon=":material/check_circle:")
        if not candidate.strip():
            st.caption("Name the candidate to enable sealing.")
