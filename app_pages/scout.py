import streamlit as st

from forced_hand import load_doc

st.markdown(
    "Paste this into any AI that can **search the web** (Claude, ChatGPT, Gemini, Perplexity). "
    "It returns a table plus CSV rows you can paste into a file and upload on 'My sealed log'. "
    "Re-score its picks yourself before sealing: the AI can be wrong or out of date."
)
prompt = load_doc("AI_SCOUT_PROMPT.md")
c1, c2 = st.columns(2)
c1.download_button("Download the prompt", prompt, "AI_SCOUT_PROMPT.md", "text/markdown",
                   icon=":material/download:", width="stretch")
with c2:
    st.page_link("app_pages/watch.py", label="Open the 2027 watch list", icon=":material/visibility:")
st.code(prompt, language="markdown", wrap_lines=True)
