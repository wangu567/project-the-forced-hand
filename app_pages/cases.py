import streamlit as st

from forced_hand import DOCS

st.caption("Deep Forced Hand analyses of live situations, newest first. Written before the outcome.")

cases = sorted((DOCS / "cases").glob("*.md"), reverse=True)
if not cases:
    st.info("No live cases yet.", icon=":material/inbox:")
    st.stop()

names = {p.stem.replace("_", " ", 1).replace("_", " ").capitalize(): p for p in cases}
choice = st.selectbox("Case", list(names))
text = names[choice].read_text(encoding="utf-8")
st.download_button("Download this case (Markdown)", text, names[choice].name, "text/markdown",
                   icon=":material/download:")
st.markdown(text)
