import streamlit as st

from forced_hand import load_catalogue

st.caption("Scored WITH HINDSIGHT: a teaching list, not evidence.")

df = load_catalogue()
c1, c2 = st.columns([1, 3], vertical_alignment="bottom")
year = c1.segmented_control("Year", ["All", "2025", "2026"], default="All")
query = c2.text_input("Filter by market or actor", placeholder="e.g. oil, gold, yen")

view = df if year in (None, "All") else df[df["year"] == int(year)]
if query:
    q = query.lower()
    view = view[view["market"].str.lower().str.contains(q) | view["forced_actor"].str.lower().str.contains(q)]

st.dataframe(
    view,
    hide_index=True,
    column_config={
        "year": st.column_config.NumberColumn("Year", format="%d"),
        "when": "When",
        "market": st.column_config.TextColumn("Market", pinned=True),
        "forced_actor": "Who was forced",
        "what_happened": "What happened",
        "score": st.column_config.ProgressColumn("Score", min_value=0, max_value=5, format="%d/5"),
        "law": "Law",
        "retail_window": "Retail window?",
        "lesson": "Lesson",
    },
    alt="Forced hands of 2025 and 2026 with scores and lessons",
)

st.subheader("What the two years teach")
st.markdown(
    "- **Both parts = tradable:** Hormuz oil, the NZD and USD first hikes, central-bank gold, the post-tariff dollar.\n"
    "- **Forced but too fast:** crypto liquidation, April 2025 Treasuries, one-day sanctions.\n"
    "- **Rules cut both ways:** tariffs created forced hands (copper, silver) and tariff U-turns ended them; "
    "index providers rewrote rating floors for French and Belgian bonds.\n"
    "- **Oil 2025 vs 2026:** no barrels lost = fade (June 2025); 90%+ of Hormuz flow lost = follow (March 2026)."
)
