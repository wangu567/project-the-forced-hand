import streamlit as st

from forced_hand import load_doc

st.download_button("Download all checklists (Markdown)", load_doc("CHECKLISTS.md"), "FORCED_HAND_CHECKLISTS.md",
                   "text/markdown", icon=":material/download:")
st.markdown(load_doc("CHECKLISTS.md"))
