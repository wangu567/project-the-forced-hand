"""Scenario fan chart for a live case: judgment paths, current price, 'priced in?' odds and a trade P&L check."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st


def load_scenarios(path: str) -> dict:
    """Read fresh every run (tiny file), so edits to a case's .json show up without a reboot."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


@st.cache_data(ttl=900, show_spinner=False)
def live_price(ticker: str) -> tuple[float, str] | None:
    """Last hourly price from Yahoo; None if unavailable (the app then uses the case's fallback)."""
    try:
        import yfinance as yf

        h = yf.Ticker(ticker).history(period="5d", interval="1h")
        if h.empty:
            return None
        ts = h.index[-1].tz_convert("UTC").strftime("%d %b %Y %H:%M UTC")
        return float(h["Close"].iloc[-1]), f"Yahoo {ticker}, last hourly price {ts}"
    except Exception:
        return None


OIL_UNITS = {
    "sym": "$", "axis": "$ / bbl", "per": "$/bbl", "size_label": "Barrels", "size_default": 100, "size_step": 10,
    "size_help": "1 standard Brent contract = 1,000 barrels; many CFDs trade in 1-100 barrel units.",
    "size_word": "bbl", "money_divisor_is_price": False, "dec": 1,
    "chart_alt": "Brent scenario paths to end-March 2027 with today's price line: stalemate ends near today's price, "
                 "deal lower, escalation above 100",
    "contracts": [1000, 100], "contract_help": "1,000 bbl = a standard Brent or WTI option. 100 bbl is roughly a micro contract.",
    "name": "Brent",
}


def units(spec: dict) -> dict:
    """Display units for a case; oil defaults, overridden by the case's optional "units" block."""
    return {**OIL_UNITS, **spec.get("units", {})}


def build_paths(spec: dict) -> pd.DataFrame:
    """Daily mid/low/high per scenario, linearly interpolated between the given points."""
    frames = []
    for s in spec["scenarios"]:
        pts = pd.DataFrame(s["points"], columns=["date", "mid", "low", "high"])
        pts["date"] = pd.to_datetime(pts["date"])
        daily = pts.set_index("date").resample("D").asfreq().interpolate("time")
        daily.columns = [f"{s['name']}", f"{s['name']}_low", f"{s['name']}_high"]
        frames.append(daily)
    return pd.concat(frames, axis=1).ffill()


def fan_chart(spec: dict, probs: dict[str, float], now: float, entry: float | None) -> tuple[dict, pd.DataFrame]:
    df = build_paths(spec)
    names = [s["name"] for s in spec["scenarios"]]
    df["Probability-weighted"] = sum(df[n] * probs[n] for n in names)
    for n in names:
        df[f"{n}_width"] = df[f"{n}_high"] - df[f"{n}_low"]
    u = units(spec)
    data = df.round(max(u["dec"], 1)).reset_index()

    band = {"type": "line", "stackStrategy": "all", "showSymbol": False,
            "tooltip": {"show": False}, "lineStyle": {"width": 0}}
    series = []
    for n in names:
        series.append({**band, "name": n, "stack": n, "encode": {"x": "date", "y": f"{n}_low"}})
        series.append({**band, "name": n, "stack": n, "encode": {"x": "date", "y": f"{n}_width"},
                       "areaStyle": {"opacity": 0.15}})
        series.append({"type": "line", "name": n, "showSymbol": False, "lineStyle": {"width": 2},
                       "endLabel": {"show": True, "formatter": "{a}"},
                       "encode": {"x": "date", "y": n, "tooltip": [n, f"{n}_low", f"{n}_high"]}})
    price_lines = [{"name": f"Now {u['sym']}{now:.2f}", "yAxis": round(now, 2)}]
    if entry is not None and abs(entry - now) > 0.005:
        price_lines.append({"name": f"Entry {u['sym']}{entry:.2f}", "yAxis": round(entry, 2)})
    series.append({
        "type": "line", "name": "Probability-weighted", "showSymbol": False,
        "lineStyle": {"width": 2, "type": "dashed"},
        "endLabel": {"show": True, "formatter": "Weighted"},
        "encode": {"x": "date", "y": "Probability-weighted"},
        "markLine": {"symbol": "none", "label": {"formatter": "{b}", "position": "insideEndTop"},
                     "data": [{"name": label, "xAxis": d} for d, label in spec.get("events", [])] + price_lines},
    })
    option = {
        "dataset": {"source": data},
        "legend": {"data": names + ["Probability-weighted"]},
        "tooltip": {"trigger": "axis", "valueFormatter": f"{u['sym']}%.{u['dec']}f"},
        "grid": {"right": 90},
        "xAxis": {"type": "time"},
        "yAxis": {"type": "value", "scale": True, "name": u["axis"]},
        "series": series,
    }
    return option, df


def implied_odds(spec: dict, price: float, middle_prob: float) -> dict[str, float] | None:
    """Odds that make the probability-weighted END price equal today's price.

    Holds the middle path's probability fixed (one equation, three unknowns) and splits the rest
    between the lowest and highest paths. Returns None if no valid split exists.
    """
    ends = {s["name"]: s["points"][-1][1] for s in spec["scenarios"]}
    order = sorted(ends, key=ends.get)
    low, mid, high = order[0], order[len(order) // 2], order[-1]
    rest = 1 - middle_prob
    if rest <= 0 or len(order) != 3:
        return None
    p_high = (price - middle_prob * ends[mid] - rest * ends[low]) / (ends[high] - ends[low])
    if not 0 <= p_high <= rest:
        return None
    return {low: rest - p_high, mid: middle_prob, high: p_high}


def render(spec: dict, key: str) -> None:
    u = units(spec)
    sym, per, word = u["sym"], u["per"], u["size_word"]
    names = [s["name"] for s in spec["scenarios"]]
    ends = {s["name"]: s["points"][-1][1] for s in spec["scenarios"]}
    end_lo = {s["name"]: s["points"][-1][2] for s in spec["scenarios"]}
    end_hi = {s["name"]: s["points"][-1][3] for s in spec["scenarios"]}
    end_date = spec["scenarios"][0]["points"][-1][0]

    st.subheader("Price scenarios", divider="gray")
    st.caption(f"{spec['instrument']} · as of {spec['as_of']} · {spec['note']}")

    live = live_price(spec["ticker"]) if spec.get("ticker") else None
    now, source = live if live else (spec["fallback_price"], spec.get("fallback_note", "saved price"))

    cols = st.columns(len(names))
    raw = {}
    for col, s in zip(cols, spec["scenarios"]):
        raw[s["name"]] = col.slider(f"{s['name']} (%)", 0, 100, int(round(s["prob"] * 100)), step=5,
                                    key=f"{key}_{s['name']}", help=s["why"])
    total = sum(raw.values()) or 1
    probs = {n: raw[n] / total for n in names}
    if total != 100:
        st.caption(f"Your weights add to {total}%; they are rescaled to 100%.")

    with st.container(border=True):
        st.markdown("**Trade check**")
        c1, c2, c3 = st.columns(3, vertical_alignment="bottom")
        side = c1.segmented_control("Direction", ["Buy", "Sell"], default="Buy", key=f"{key}_side")
        entry = c2.number_input(f"Entry price ({per})", min_value=0.01, value=float(round(now, 2)), step=0.5,
                                key=f"{key}_entry")
        size = c3.number_input(u["size_label"], min_value=1, value=u["size_default"], step=u["size_step"],
                               key=f"{key}_size", help=u["size_help"])
        st.caption(f"Current price {sym}{now:.2f} · {source}. Costs, spread and overnight financing are not included.")
    money = (lambda x: x * size / entry) if u["money_divisor_is_price"] else (lambda x: x * size)

    option, df = fan_chart(spec, probs, now, entry)
    sign = 1 if side != "Sell" else -1

    weighted_end = df.iloc[-1]["Probability-weighted"]
    m1, m2, m3 = st.columns(3)
    m1.metric("Current price", f"{sym}{now:.2f}")
    m2.metric("Your weighted end price", f"{sym}{weighted_end:.{u['dec']}f}", f"{weighted_end - now:+.{u['dec']}f} vs now")
    exp_pnl = sign * (weighted_end - entry)
    m3.metric(f"Expected P&L ({side or 'Buy'})", f"{exp_pnl:+.2f} {per}", f"${money(exp_pnl):+,.0f} on {size:,} {word}",
              delta_color="normal" if exp_pnl else "off")

    st.echarts_chart(
        option,
        height=430,
        alt=u["chart_alt"],
    )

    rows = []
    for n in names:
        pnl_mid = sign * (ends[n] - entry)
        pnl_a, pnl_b = sign * (end_lo[n] - entry), sign * (end_hi[n] - entry)
        rows.append({
            "Path": n,
            "Your odds": probs[n],
            f"Price on {end_date}": ends[n],
            f"P&L {per} (central)": round(pnl_mid, 2),
            "P&L % (central)": pnl_mid / entry,
            f"P&L {per} (range)": f"{min(pnl_a, pnl_b):+.1f} to {max(pnl_a, pnl_b):+.1f}",
            f"P&L $ on {size:,} {word}": round(money(pnl_mid)),
        })
    st.dataframe(
        pd.DataFrame(rows),
        hide_index=True,
        column_config={
            "Your odds": st.column_config.NumberColumn(format="percent"),
            f"Price on {end_date}": st.column_config.NumberColumn(format=f"{sym}%.{u['dec']}f"),
            "P&L % (central)": st.column_config.NumberColumn(format="percent"),
            f"P&L $ on {size:,} {word}": st.column_config.NumberColumn(format="dollar"),
        },
        alt="Profit or loss at the end of each path for the chosen trade",
    )
    stale = next((n for n in names if n.lower().startswith("stale")), None)
    if stale:
        p = sign * (ends[stale] - entry)
        verdict = "a profit" if p > 1 else "a loss" if p < -1 else "about break-even"
        st.info(f"If the {stale.lower()} plays out, a {(side or 'Buy').lower()} at {sym}{entry:.2f} ends near "
                f"{sym}{ends[stale]:.0f}: {p:+.2f} {per} ({p / entry:+.1%}), {verdict}. "
                f"The range for that path is {sym}{end_lo[stale]:.0f}-{end_hi[stale]:.0f}.",
                title=f"{stale} answer", icon=":material/calculate:")

    st.subheader("Is it priced in?", divider="gray")
    mid_name = sorted(ends, key=ends.get)[1]
    implied = implied_odds(spec, now, probs[mid_name])
    if implied is None:
        st.warning(f"No mix of these paths matches {sym}{now:.2f} with {mid_name.lower()} at {probs[mid_name]:.0%}. "
                   "The price sits outside the paths' end values.", title="Outside the paths")
    else:
        hi_name = max(ends, key=ends.get)
        cols = st.columns(len(names))
        for col, n in zip(cols, sorted(ends, key=ends.get)):
            col.metric(f"Market-implied {n.lower()}", f"{implied[n]:.0%}", f"{implied[n] - probs[n]:+.0%} vs your odds",
                       delta_color="off")
        gap = probs[hi_name] - implied[hi_name]
        lean = ("you see MORE upside risk than the market prices" if gap > 0.03
                else "you see LESS upside risk than the market prices" if gap < -0.03 else "you and the market roughly agree")
        st.caption(
            f"Method: the odds that make the weighted end price equal today's {sym}{now:.2f}, holding {mid_name.lower()} at "
            f"your {probs[mid_name]:.0%}. Read: {lean}. Futures prices are not pure forecasts (risk premium, "
            "contract roll), so treat this as a rough read."
        )
