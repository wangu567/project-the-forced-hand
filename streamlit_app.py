import streamlit as st

from forced_hand import empty_log

st.set_page_config(page_title="Project The Forced Hand", page_icon=":material/front_hand:", layout="wide")

if "log" not in st.session_state:
    st.session_state.log = empty_log()

CASES = st.Page("app_pages/cases.py", title="Live cases", icon=":material/oil_barrel:", default=True,
                help="Deep Forced Hand analyses of live situations (e.g. Brent and Iran's revenue cliff), written before the outcome.")

# Share mode: ?share=cases shows only the Live cases page, with no menu.
if st.query_params.get("share") == "cases":
    page = st.navigation([CASES], position="hidden")
    st.title("The Forced Hand: Live cases", icon=":material/oil_barrel:")
    st.caption("Research, not investment advice.")
    page.run()
    st.stop()

page = st.navigation(
    [
        CASES,
        st.Page("app_pages/options_lab.py", title="Options lab", icon=":material/functions:",
                help="Value an option structure on the latest case's paths, under your odds and the market's."),
        st.Page("app_pages/transmission.py", title="Oil to Fed chain", icon=":material/account_tree:",
                help="Push each oil path through petrol, CPI, the Fed and the 2-year yield, and compare with market pricing."),
        st.Page("app_pages/home.py", title="The theory", icon=":material/front_hand:",
                help="What a forced hand is, the two-part test and the five laws."),
        st.Page("app_pages/scorer.py", title="Score a candidate", icon=":material/fact_check:",
                help="Run the two-part test and the 0-5 checklist on a new idea, then seal it into your log before the outcome."),
        st.Page("app_pages/log.py", title="My sealed log", icon=":material/lock:",
                help="Your sealed calls: add outcomes, check seals, download and re-upload the CSV."),
        st.Page("app_pages/watch.py", title="2027 watch list", icon=":material/visibility:",
                help="Twelve 2027 candidates scored on 11 Dec 2026, with triggers and kill switches."),
        st.Page("app_pages/catalogue.py", title="2025-26 catalogue", icon=":material/history:",
                help="Past forced hands across all markets, scored with hindsight, for learning only."),
        st.Page("app_pages/checklists.py", title="Checklists", icon=":material/checklist:",
                help="Every checklist for trading forced-hand setups, in the order you use them."),
        st.Page("app_pages/process.py", title="Trading process", icon=":material/route:",
                help="The step-by-step process for trading forced actors, from scan to review."),
        st.Page("app_pages/scout.py", title="AI scout prompt", icon=":material/smart_toy:",
                help="A copy-ready prompt so any AI with web search can hunt for forced trades."),
    ],
    position="top",
)

st.title("Project The Forced Hand", icon=":material/front_hand:")
st.caption(f"{page.title} · Research, not investment advice.")
page.run()
