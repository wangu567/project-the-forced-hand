"""Scenario fan chart for a live case: judgment paths with ranges and editable probabilities."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st


@st.cache_data
def load_scenarios(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def build_paths(spec: dict) -> pd.DataFrame:
    """Daily mid/low/high per scenario, linearly interpolated between the given points."""
    frames = []
    for s in spec["scenarios"]:
        pts = pd.DataFrame(s["points"], columns=["date", "mid", "low", "high"])
        pts["date"] = pd.to_datetime(pts["date"])
        daily = pts.set_index("date").resample("D").asfreq().interpolate("time")
        daily.columns = [f"{s['name']}", f"{s['name']}_low", f"{s['name']}_high"]
        frames.append(daily)
    df = pd.concat(frames, axis=1).ffill()
    return df


def fan_chart(spec: dict, probs: dict[str, float]) -> tuple[dict, pd.DataFrame]:
    df = build_paths(spec)
    names = [s["name"] for s in spec["scenarios"]]
    df["Probability-weighted"] = sum(df[n] * probs[n] for n in names)
    for n in names:
        df[f"{n}_width"] = df[f"{n}_high"] - df[f"{n}_low"]
    data = df.round(1).reset_index()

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
    series.append({
        "type": "line", "name": "Probability-weighted", "showSymbol": False,
        "lineStyle": {"width": 2, "type": "dashed"},
        "endLabel": {"show": True, "formatter": "Weighted"},
        "encode": {"x": "date", "y": "Probability-weighted"},
        "markLine": {"symbol": "none", "label": {"formatter": "{b}", "position": "insideEndTop"},
                     "data": [{"name": label, "xAxis": d} for d, label in spec.get("events", [])]},
    })
    option = {
        "dataset": {"source": data},
        "legend": {"data": names + ["Probability-weighted"]},
        "tooltip": {"trigger": "axis", "valueFormatter": "$%.1f"},
        "grid": {"right": 90},
        "xAxis": {"type": "time"},
        "yAxis": {"type": "value", "scale": True, "name": "$ / bbl"},
        "series": series,
    }
    return option, df


def render(spec: dict, key: str) -> None:
    names = [s["name"] for s in spec["scenarios"]]
    st.subheader("Price scenarios", divider="gray")
    st.caption(f"{spec['instrument']} · as of {spec['as_of']} · {spec['note']}")

    cols = st.columns(len(names))
    raw = {}
    for col, s in zip(cols, spec["scenarios"]):
        raw[s["name"]] = col.slider(f"{s['name']} (%)", 0, 100, int(round(s["prob"] * 100)), step=5,
                                    key=f"{key}_{s['name']}", help=s["why"])
    total = sum(raw.values()) or 1
    probs = {n: raw[n] / total for n in names}
    if total != 100:
        st.caption(f"Your weights add to {total}%; they are rescaled to 100%.")

    option, df = fan_chart(spec, probs)
    start = df.iloc[0][names[0]]
    end = df.iloc[-1]
    weighted = end["Probability-weighted"]
    up = max(end[n] for n in names) - start
    down = min(end[n] for n in names) - start

    m1, m2, m3 = st.columns(3)
    m1.metric("Weighted price at the end", f"${weighted:.0f}", f"{weighted - start:+.1f} vs ${start:.0f} today")
    m2.metric("Best-case path move", f"{up:+.0f} $/bbl", help="Highest scenario's central path at the end vs today.")
    m3.metric("Worst-case path move", f"{down:+.0f} $/bbl", help="Lowest scenario's central path at the end vs today.")

    st.echarts_chart(
        option,
        height=430,
        alt="Brent scenario paths to end-March 2027: deal falls to the 70s, stalemate drifts near 82, escalation jumps above 100",
    )
    st.table(
        {s["name"]: f"{probs[s['name']]:.0%} · {s['why']} · ends ${s['points'][-1][2]}-{s['points'][-1][3]}"
         for s in spec["scenarios"]},
        border="horizontal",
        alt="Scenario probabilities, drivers and end ranges",
    )
