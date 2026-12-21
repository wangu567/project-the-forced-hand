# Project The Forced Hand

A research app for one idea: **prices move reliably only when someone must trade whatever the price, and the market has not priced it yet.**

The rule: trade only with **a forced factor AND a visible reason to last**, and name the **kill switch** before you start.

## Pages
- **The theory**: two-part test, model F × (1 − π) / D, five laws.
- **Score a candidate**: checklist, verdict, and a timestamped, fingerprinted seal *before* the outcome.
- **My sealed log**: add outcomes, check seals, download/upload your CSV (the app stores nothing between visits).
- **2027 watch list**: 12 candidates sealed on 11 Dec 2026 with triggers and kill switches.
- **2025-26 catalogue**: past forced hands, scored with hindsight (teaching only).
- **Trading process**: scan → name the actor → reason to last + kill switch → priced? → seal → route through a tested rule → manage → record → review.
- **AI scout prompt**: `docs/AI_SCOUT_PROMPT.md`, copy-ready for any AI with web search; outputs CSV rows the log can import.
- **Checklists**: `docs/CHECKLISTS.md`, every checklist for trading forced-hand setups in the order you use them (two-part test, 0-5 score, Giant Checklist, options read, CME futures order book read, entry, manage). Also the Checklists page in the app.

## Run locally
```
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Deploy
Streamlit Community Cloud → New app → this repo, branch `main`, file `streamlit_app.py`.

Research, not investment advice.

## Share only the Live cases
- Quick: add `?share=cases` to the app URL, e.g. `https://<your-app>.streamlit.app/?share=cases` (no menu shown).
- Clean separate link: Streamlit Community Cloud → New app → this repo, branch `main`, file **`live_cases.py`**,
  custom subdomain e.g. `forced-hand-live`.
