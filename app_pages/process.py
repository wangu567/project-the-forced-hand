import streamlit as st

from forced_hand import load_doc

st.download_button("Download the process (Markdown)", load_doc("PROCESS.md"), "FORCED_HAND_PROCESS.md",
                   "text/markdown", icon=":material/download:")
st.markdown(load_doc("PROCESS.md"))
