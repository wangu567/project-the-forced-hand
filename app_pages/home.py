import streamlit as st

st.markdown(
    "**Prices move reliably only when someone *must* trade whatever the price, "
    "and the market has not priced it yet.** Everything else is a story."
)

with st.container(border=True):
    st.subheader("The two-part test", divider="gray")
    left, right = st.columns(2)
    with left:
        st.markdown(
            "**:material/front_hand: 1. A forced factor**\n\n"
            "A named actor who *must* trade whatever the price: a margin call, a fund mandate, "
            "a physical need, a central bank starting a cycle."
        )
    with right:
        st.markdown(
            "**:material/schedule: 2. A visible reason to last**\n\n"
            "You can see why the pressure keeps going for weeks, **and** you can name the "
            "**kill switch** that would end it (supply returns, rule changed, policy U-turn)."
        )
    st.info("Exit when the kill switch flips, not on a feeling about price.", icon=":material/power_settings_new:")

st.subheader("The model")
st.latex(r"\text{expected move} \approx \frac{F \times (1 - \pi)}{D}")
st.table(
    {
        "F": "Size of the forced flow",
        "π (pi)": "Share already priced in (0 to 1)",
        "D": "Depth of the market (how much it can absorb)",
    },
    border="horizontal",
    width="content",
    alt="Meaning of the three terms in the forced-hand model",
)

st.subheader("Five laws")
st.markdown(
    "1. **Price-insensitive flow.** Only flows that ignore price push price.\n"
    "2. **Only the unpriced part pays.** If it is known and priced, it is a trap.\n"
    "3. **Ongoing beats one-off.** Steady pressure lasts; one-off defences fade.\n"
    "4. **The stronger forced hand wins, until it can't.** Defenders win until reserves or supply run out.\n"
    "5. **See it in time.** If you can't see it before most of the move, it is not yours."
)

st.subheader("How the 2025-26 cases sort")
st.table(
    {
        "Forced factor": [":green[Yes]", ":green[Yes]", ":red[No]", ":red[No]"],
        "Reason to last": [":green[Yes]", ":red[No]", ":green[Yes, a story]", ":red[No]"],
        "Result": ["**Tradable**", "Too fast", "Not a forced hand", "Noise"],
        "Examples": [
            "Hormuz oil 2026, A1 hikes (NZD, USD), central-bank gold",
            "Crypto liquidation, April 2025 Treasuries, one-day sanctions",
            "Japan bond yields, the 2025 yen slide",
            "Gold's -5.7% day, Oct 2025",
        ],
    },
    hide_index=True,
    alt="Cases from 2025 and 2026 sorted by the two-part test",
)

st.warning(
    "Money goes only through tested rules (Event Book A1 and B1, the COT book). "
    "Everything else is sealed into the log first and judged later.",
    title="The honest rule",
    icon=":material/gavel:",
)


import explainer  # noqa: E402

st.subheader("In simple words", divider="gray")
explainer.intro("home")
