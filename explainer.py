"""Plain-words theory summary and glossary, shared by the full app and the share-only Live cases app."""
import pandas as pd
import streamlit as st

from forced_hand import DATA, DOCS


def load_glossary() -> pd.DataFrame:
    return pd.read_csv(DATA / "glossary.csv")


def theory() -> None:
    st.markdown((DOCS / "SIMPLE_THEORY.md").read_text(encoding="utf-8"))


def glossary(key: str) -> None:
    g = load_glossary()
    q = st.text_input("Search a word", placeholder="e.g. backwardation", key=f"{key}_gloss_q",
                      icon=":material/search:")
    if q:
        mask = g.apply(lambda col: col.str.contains(q, case=False, na=False)).any(axis=1)
        g = g[mask]
    st.dataframe(
        g,
        hide_index=True,
        column_config={
            "term": st.column_config.TextColumn("Word", pinned=True, width="medium"),
            "meaning": st.column_config.TextColumn("What it means", width="large"),
            "like...": st.column_config.TextColumn("It's like...", width="large"),
        },
        alt="Glossary of trading words with simple meanings and kid-friendly comparisons",
    )
    st.caption(f"{len(g)} words.")


def intro(key: str) -> None:
    """Two expanders: the theory in simple words, and the glossary."""
    with st.expander("New here? The idea in simple words", icon=":material/child_care:"):
        theory()
    with st.expander("Glossary: what the words mean", icon=":material/menu_book:"):
        glossary(key)
