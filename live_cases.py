"""Stand-alone 'Live cases' app: deploy this file on its own to share only the live cases."""
import streamlit as st

st.set_page_config(page_title="The Forced Hand: Live cases", page_icon=":material/oil_barrel:", layout="wide")
page = st.navigation(
    [st.Page("app_pages/cases.py", title="Live cases", icon=":material/oil_barrel:")], position="hidden"
)
st.title("The Forced Hand: Live cases", icon=":material/oil_barrel:")
st.caption("Research, not investment advice.")
page.run()
