import streamlit as st

from forced_hand import DOCS
from scenarios import load_scenarios, render
import gaps
import explainer

st.caption("Deep Forced Hand analyses of live situations, newest first. Written before the outcome.")
explainer.intro("cases")

cases = sorted((DOCS / "cases").glob("*.md"), reverse=True)
if not cases:
    st.info("No live cases yet.", icon=":material/inbox:")
    st.stop()


def label(p) -> str:
    first = p.read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip()
    return first or p.stem


names = {label(p): p for p in cases}
choice = st.selectbox("Case", list(names))
path = names[choice]
text = path.read_text(encoding="utf-8")

spec_path = path.with_suffix(".json")
if spec_path.exists():
    spec = load_scenarios(str(spec_path))
    render(spec, key=path.stem)
    if spec.get("gaps"):
        gaps.render(spec, key=path.stem)

st.download_button("Download this case (Markdown)", text, path.name, "text/markdown", icon=":material/download:")
st.markdown(text)
