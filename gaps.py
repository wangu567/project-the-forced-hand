"""'Gaps to watch' panel: futures curve, option-implied vol, and speculator positioning (COT)."""

from __future__ import annotations

import io
from datetime import date

import numpy as np
import pandas as pd
import requests
import streamlit as st

MONTH_CODES = "FGHJKMNQUVXZ"
ICE_URL = "https://www.ice.com/publicdocs/futures/COTHist{year}.csv"
CFTC_URL = "https://publicreporting.cftc.gov/resource/72hh-3qpy.json"
UA = {"User-Agent": "forced-hand-research/1.0"}


# ---------- data ----------
@st.cache_data(ttl=3600, show_spinner=False)
def futures_curve(root: str, months: int = 9) -> pd.DataFrame:
    """Last price of the next `months` monthly contracts on Yahoo (e.g. BZG27.NYM)."""
    import yfinance as yf

    today = date.today()
    rows = []
    for k in range(1, months + 3):
        m = (today.month - 1 + k) % 12
        y = today.year + (today.month - 1 + k) // 12
        ticker = f"{root}{MONTH_CODES[m]}{str(y)[-2:]}.NYM"
        try:
            h = yf.Ticker(ticker).history(period="5d")["Close"].dropna()
        except Exception:
            continue
        if len(h):
            rows.append({"contract": f"{pd.Timestamp(y, m + 1, 1):%b %y}", "price": round(float(h.iloc[-1]), 2)})
        if len(rows) >= months:
            break
    return pd.DataFrame(rows)


@st.cache_data(ttl=3600, show_spinner=False)
def vol_gauge(index: str, underlying: str) -> dict | None:
    import yfinance as yf

    try:
        v = yf.Ticker(index).history(period="2y")["Close"].dropna()
        p = yf.Ticker(underlying).history(period="6mo")["Close"].dropna()
    except Exception:
        return None
    if v.empty or p.empty:
        return None
    r = np.log(p).diff().dropna()
    return {
        "implied": float(v.iloc[-1]),
        "pctile": float((v < v.iloc[-1]).mean()),
        "low": float(v.min()),
        "high": float(v.max()),
        "real20": float(r.iloc[-20:].std() * np.sqrt(252) * 100),
        "real60": float(r.iloc[-60:].std() * np.sqrt(252) * 100),
    }


@st.cache_data(ttl=6 * 3600, show_spinner=False)
def ice_brent_cot(years: int = 3) -> pd.DataFrame:
    """Managed-money positions in ICE Brent futures (ICE's public COT history files)."""
    frames = []
    for y in range(date.today().year - years + 1, date.today().year + 1):
        try:
            r = requests.get(ICE_URL.format(year=y), headers=UA, timeout=30)
            r.raise_for_status()
        except Exception:
            continue
        df = pd.read_csv(io.StringIO(r.content.decode("utf-8-sig")), low_memory=False)
        df = df[df["Market_and_Exchange_Names"].str.strip() == "ICE Brent Crude Futures - ICE Futures Europe"]
        frames.append(pd.DataFrame({
            "date": pd.to_datetime(df["As_of_Date_Form_MM/DD/YYYY"], format="%m/%d/%Y"),
            "long": pd.to_numeric(df["M_Money_Positions_Long_All"]),
            "short": pd.to_numeric(df["M_Money_Positions_Short_All"]),
            "oi": pd.to_numeric(df["Open_Interest_All"]),
        }))
    return _finish(frames)


@st.cache_data(ttl=6 * 3600, show_spinner=False)
def cftc_cot(code: str, years: int = 3) -> pd.DataFrame:
    """Managed-money positions from the CFTC disaggregated futures report (e.g. 067651 = NYMEX WTI)."""
    since = f"{date.today().year - years + 1}-01-01T00:00:00"
    params = {
        "$where": f"cftc_contract_market_code='{code}' AND report_date_as_yyyy_mm_dd >= '{since}'",
        "$select": "report_date_as_yyyy_mm_dd,m_money_positions_long_all,m_money_positions_short_all,open_interest_all",
        "$order": "report_date_as_yyyy_mm_dd", "$limit": 5000,
    }
    try:
        r = requests.get(CFTC_URL, params=params, headers=UA, timeout=30)
        r.raise_for_status()
        raw = pd.DataFrame(r.json())
    except Exception:
        return pd.DataFrame()
    if raw.empty:
        return raw
    return _finish([pd.DataFrame({
        "date": pd.to_datetime(raw["report_date_as_yyyy_mm_dd"]),
        "long": pd.to_numeric(raw["m_money_positions_long_all"]),
        "short": pd.to_numeric(raw["m_money_positions_short_all"]),
        "oi": pd.to_numeric(raw["open_interest_all"]),
    })])


def _finish(frames: list[pd.DataFrame]) -> pd.DataFrame:
    if not frames:
        return pd.DataFrame()
    df = pd.concat(frames).drop_duplicates("date").sort_values("date").reset_index(drop=True)
    df["net"] = df["long"] - df["short"]
    df["net_pct_oi"] = df["net"] / df["oi"]
    lo, hi = df["net"].min(), df["net"].max()
    df["cot_index"] = (df["net"] - lo) / (hi - lo) if hi > lo else 0.5
    return df


# ---------- view ----------
def _crowd_read(idx: float) -> tuple[str, str]:
    if idx <= 0.2:
        return "Crowded SHORT", "Funds hold near their biggest bet against oil: a supply shock would force them to buy."
    if idx >= 0.8:
        return "Crowded LONG", "Funds hold near their biggest bet on oil: a deal would force them to sell."
    return "Not crowded", "Funds are in the middle of their range: no forced buyer or seller from positioning."


def render(spec: dict, key: str) -> None:
    g = spec["gaps"]
    st.subheader("Gaps to watch", divider="gray")
    st.caption("Where today's price might be wrong. Information only: none of these is a tested trade rule. "
               "Data refreshes hourly (curve, vol) and every 6 hours (positioning).")

    tab_curve, tab_vol, tab_pos = st.tabs([":material/show_chart: Futures curve", ":material/bolt: Option volatility",
                                           ":material/groups: Positioning"])

    with tab_curve:
        with st.spinner("Loading the curve..."):
            curve = futures_curve(g["curve_root"])
        if len(curve) < 2:
            st.warning("Curve data is not available right now.", title="No data")
        else:
            front, back = curve.iloc[0], curve.iloc[-1]
            n = len(curve) - 1
            slope = (front["price"] - back["price"]) / n
            shape = "Backwardation (later months cheaper)" if slope > 0.05 else (
                "Contango (later months dearer)" if slope < -0.05 else "Flat")
            c1, c2, c3 = st.columns(3)
            c1.metric(f"Front ({front['contract']})", f"${front['price']:.2f}")
            c2.metric(f"{back['contract']} contract", f"${back['price']:.2f}", f"{back['price'] - front['price']:+.2f}",
                      delta_color="off")
            c3.metric("Roll per month", f"${slope:+.2f}", shape, delta_color="off",
                      help="Average price step from one month to the next. In backwardation a buyer who holds a later "
                           "contract gains this each month if spot stays flat; a seller pays it.")
            st.echarts_chart(
                {
                    "dataset": {"source": curve},
                    "tooltip": {"trigger": "axis", "valueFormatter": "$%.2f"},
                    "xAxis": {"type": "category"},
                    "yAxis": {"type": "value", "scale": True, "name": "$ / bbl"},
                    "series": [{"type": "line", "name": "Price", "encode": {"x": "contract", "y": "price"},
                                "label": {"show": True, "formatter": "${@price}"}}],
                },
                height=300,
                alt=f"Brent futures curve: {shape.split(' (')[0].lower()}, from ${front['price']:.0f} "
                    f"in {front['contract']} to ${back['price']:.0f} in {back['contract']}",
            )
            st.caption("The gap: in a stalemate a buyer earns this roll even if spot does nothing. "
                       "It is a known risk premium, not hidden information.")

    with tab_vol:
        v = vol_gauge(g["vol_index"], spec.get("ticker", "BZ=F"))
        if v is None:
            st.warning("Volatility data is not available right now.", title="No data")
        else:
            c1, c2, c3 = st.columns(3)
            c1.metric(f"Implied vol ({g['vol_index']})", f"{v['implied']:.1f}%",
                      help="Option-implied annual volatility. OVX is on WTI options, the closest public gauge for oil.")
            c2.metric("Rank in 2 years", f"{v['pctile']:.0%}", f"range {v['low']:.0f}-{v['high']:.0f}",
                      delta_color="off")
            c3.metric("Actual vol 20d / 60d", f"{v['real20']:.0f}% / {v['real60']:.0f}%")
            months = (pd.Timestamp(spec["scenarios"][0]["points"][-1][0]) - pd.Timestamp.today()).days / 30.4
            sd = v["implied"] / 100 * np.sqrt(max(months, 0.1) / 12)
            ends = {s["name"]: s["points"][-1][1] for s in spec["scenarios"]}
            start = spec["scenarios"][0]["points"][0][1]
            moves = ", ".join(f"{n} {np.log(p / start) / sd:+.1f} sd" for n, p in ends.items())
            cheap = v["implied"] < 0.9 * v["real60"] and v["pctile"] < 0.3
            st.markdown(f"One standard deviation to the end of the paths is about **{sd:.0%}**. "
                        f"The scenario moves are: {moves}.")
            st.caption(("Options look CHEAP vs recent moves: a gap worth watching. " if cheap else
                        "Options are not cheap vs recent moves: the fork already looks priced in volatility. ")
                       + "Your research: volatility gauges forecast size, not direction.")

    with tab_pos:
        sources = []
        if g.get("cot_ice_brent"):
            sources.append(("ICE Brent", ice_brent_cot))
        for name, code in g.get("cot_cftc", {}).items():
            sources.append((name, lambda c=code: cftc_cot(c)))
        data = {}
        with st.spinner("Loading positioning..."):
            for name, fn in sources:
                df = fn()
                if not df.empty:
                    data[name] = df
        if not data:
            st.warning("Positioning data is not available right now.", title="No data")
        else:
            cols = st.columns(len(data))
            for col, (name, df) in zip(cols, data.items()):
                last, prev = df.iloc[-1], df.iloc[-2]
                label, read = _crowd_read(last["cot_index"])
                with col.container(border=True):
                    st.markdown(f"**{name}: managed money** · report {last['date']:%d %b %Y}")
                    a, b = st.columns(2)
                    a.metric("Net position", f"{last['net']:+,.0f}", f"{last['net'] - prev['net']:+,.0f} on the week",
                             help="Hedge funds and CTAs: long minus short contracts (1 contract = 1,000 barrels).")
                    b.metric("COT index (3y)", f"{last['cot_index']:.0%}", label, delta_color="off",
                             help="0% = the most short in 3 years, 100% = the most long.")
                    st.caption(f"{last['net_pct_oi']:+.1%} of open interest. {read}")
                    age = (pd.Timestamp.today() - last["date"]).days
                    if age > 14:
                        st.warning(f"This report is {age} days old: the source has not published newer data yet.",
                                   icon=":material/schedule:")
            wide = pd.concat({n: d.set_index("date")["net"] for n, d in data.items()}, axis=1).sort_index().reset_index()
            st.echarts_chart(
                {
                    "dataset": {"source": wide},
                    "legend": {},
                    "tooltip": {"trigger": "axis", "valueFormatter": "%,d"},
                    "xAxis": {"type": "time"},
                    "yAxis": {"type": "value", "name": "net contracts"},
                    "series": [{"type": "line", "name": n, "showSymbol": False, "connectNulls": True,
                                "encode": {"x": "date", "y": n}} for n in data],
                },
                height=320,
                alt="Hedge fund net positions in Brent and WTI over three years",
            )
            st.caption("Weekly CFTC and ICE Commitments of Traders, positions as of Tuesday. Untested for oil: "
                       "your FX COT research found the crowd is usually wrong at extremes, but that has not been "
                       "checked on crude. Info only.")
