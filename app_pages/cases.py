import streamlit as st

from forced_hand import DOCS
from scenarios import live_price, load_scenarios, render
import explainer
import gaps

cases = sorted((DOCS / "cases").glob("*.md"), reverse=True)
if not cases:
    st.info("No live cases yet.", icon=":material/inbox:")
    st.stop()


def label(p) -> str:
    first = p.read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip()
    return first or p.stem


names = {label(p): p for p in cases}
choice = st.session_state.get("case_choice", next(iter(names)))
path = names.get(choice, cases[0])
spec_path = path.with_suffix(".json")
spec = load_scenarios(str(spec_path)) if spec_path.exists() else None

# ---- Hero: the first thing a newcomer sees ----
if spec and spec.get("hero"):
    hero = spec["hero"]
    st.header(hero["title"])
    st.markdown(hero["hook"])
    live = live_price(spec["ticker"]) if spec.get("ticker") else None
    now = live[0] if live else spec.get("fallback_price")
    cols = st.columns(len(hero["paths"]))
    for col, p in zip(cols, hero["paths"]):
        with col.container(border=True):
            st.markdown(f"### {p['emoji']} {p['label']}")
            st.markdown(f"**{p['text']}**  \n{p['range']}")
            prob = next((s["prob"] for s in spec["scenarios"] if s["name"] == p.get("scenario")), None)
            if prob is not None:
                st.caption(f"My rough odds: {prob:.0%}")
    if now:
        template = hero.get("now_caption", "Oil (Brent) today: about ${now:.0f} a barrel.")
        st.caption(template.format(now=now) + " Scroll down to move the odds yourself and see where the price could go.")
    st.divider()

explainer.intro("cases")
st.caption("Deep Forced Hand analyses of live situations, newest first. Written before the outcome.")
st.selectbox("Case", list(names), key="case_choice")
text = path.read_text(encoding="utf-8")

if spec:
    render(spec, key=path.stem)
    if spec.get("gaps"):
        gaps.render(spec, key=path.stem)

st.download_button("Download this case (Markdown)", text, path.name, "text/markdown", icon=":material/download:")
st.markdown(text)
