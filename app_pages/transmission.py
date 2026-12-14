import datetime as dt

import pandas as pd
import streamlit as st

from forced_hand import DOCS
from scenarios import live_price, load_scenarios
from transmission import cpi_known_at, fed_path, fred, project, two_year_fair


@st.cache_data(ttl=6 * 3600, show_spinner="Loading US data from FRED...")
def load_us() -> dict[str, pd.Series]:
    return {k: fred(k) for k in ("GASREGW", "CPIAUCSL", "CPILFESL", "DGS2", "DFEDTARU")}


specs = [p for p in sorted((DOCS / "cases").glob("*.json"), reverse=True)
         if load_scenarios(str(p)).get("ticker") in ("BZ=F", "CL=F")]
spec = load_scenarios(str(specs[0]))
names = [s["name"] for s in spec["scenarios"]]
probs = {s["name"]: s["prob"] for s in spec["scenarios"]}

st.header("Oil to CPI to the Fed to bonds")
st.markdown(
    "Oil moves in seconds. **Petrol, CPI, the Fed and short-term bonds follow over weeks and months.** "
    "This page pushes each oil path through that chain and compares the result with what rate markets price, "
    "to show where a slow market may not have caught up."
)
st.caption(f"Case: {specs[0].stem} · odds {', '.join(f'{n} {p:.0%}' for n, p in probs.items())}")

try:
    us = load_us()
except Exception:
    st.error("Could not load US data from FRED. Try again later.")
    st.stop()

live = live_price(spec["ticker"])
price, price_note = live if live else (spec["fallback_price"], spec.get("fallback_note", "fallback"))

with st.expander("Chain settings (rules of thumb, adjust if you disagree)", icon=":material/tune:"):
    a1, a2, a3 = st.columns(3)
    w_gas = a1.number_input("Petrol's weight in CPI (%)", 1.0, 6.0, 3.3, 0.1, key="tr_w",
                            help="Approximate share of petrol in the US CPI basket.") / 100
    pass_through = a2.slider("Pass-through of crude to the pump", 0.5, 1.2, 1.0, 0.05, key="tr_pass",
                             help="1.0 = each $1/bbl move changes petrol by $1/42 a gallon.")
    lag = a3.slider("Pump lag (months)", 0, 2, 1, key="tr_lag")
    b1, b2, b3 = st.columns(3)
    drift = b1.slider("Non-energy inflation drift (pts a month)", -0.2, 0.2, 0.0, 0.05, key="tr_drift",
                      help="Food, rent and goods inflation trend, held flat by default.")
    hike_at = b2.number_input("Fed hikes if its gauge is at or above (%)", 2.0, 6.0, 3.5, 0.1, key="tr_hike")
    cut_at = b3.number_input("Fed cuts if its gauge is at or below (%)", 0.0, 4.0, 2.5, 0.1, key="tr_cut")
    blend = st.slider("What the Fed watches: 0 = core only, 1 = headline only", 0.0, 1.0, 0.5, 0.1, key="tr_blend")

    st.markdown("**Fed meetings and what the market prices** (expected upper bound after each meeting)")
    market_default = pd.DataFrame(
        {
            "meeting": [dt.date(2027, 1, 27), dt.date(2027, 3, 17), dt.date(2027, 4, 28), dt.date(2027, 6, 16)],
            "market expects (%)": [4.45, 4.58, 4.69, 4.69],
        }
    )
    market = st.data_editor(
        market_default, hide_index=True, key="tr_market", num_rows="fixed",
        column_config={
            "meeting": st.column_config.DateColumn("Meeting", help="Check against the Fed's published calendar."),
            "market expects (%)": st.column_config.NumberColumn("Market expects (%)", format="%.2f"),
        },
        alt="Fed meeting dates and the policy rate the market expects after each",
    )
    st.caption("Defaults: CME FedWatch odds quoted on 12 Dec 2026 (Jan hike about 80%, April most likely 4.75%). "
               "Replace with live FedWatch numbers.")

cpi, core = us["CPIAUCSL"], us["CPILFESL"]
last = cpi.index[-1]
months = [last + pd.DateOffset(months=i) for i in range(1, 8)]
path, info = project(spec, price, us["GASREGW"], cpi, core, months, w_gas, pass_through, lag, drift)

st.subheader("1. Headline CPI by path")
with st.container(horizontal=True):
    st.metric(f"Headline CPI, {info['last_cpi_month']:%b %Y}", f"{info['headline_now']:.1f}%", border=True)
    st.metric("Core CPI", f"{info['core_now']:.1f}%", border=True)
    st.metric(f"Petrol, {info['gas_date']:%d %b}", f"${info['gas_now']:.2f}/gal", border=True,
              help=f"Petrol {info['gas_yoy_now']:+.1f}% a year in {info['last_cpi_month']:%b}")
    st.metric("Brent now", f"${price:.2f}", border=True, help=price_note)

weighted = sum(path[n] * probs[n] for n in names)
chart = path[names].assign(**{"Probability-weighted": weighted}).round(2).reset_index()
chart["month"] = chart["month"].dt.strftime("%b %Y")
st.echarts_chart(
    {
        "dataset": {"source": chart},
        "legend": {},
        "tooltip": {"trigger": "axis", "valueFormatter": "%.2f%%"},
        "xAxis": {"type": "category"},
        "yAxis": {"type": "value", "scale": True, "name": "CPI, % a year"},
        "series": [{"type": "line", "name": c, "encode": {"x": "month", "y": c}, "showSymbol": False,
                    "lineStyle": {"width": 2, "type": "dashed" if c == "Probability-weighted" else "solid"}}
                   for c in names + ["Probability-weighted"]],
    },
    alt="Projected US headline CPI under each oil path: escalation pushes it up, a deal pulls it down",
    height=320,
)

gas_m = us["GASREGW"].resample("MS").mean()
base = pd.DataFrame({
    "month": [m.strftime("%b %Y") for m in months],
    "petrol a year earlier ($/gal)": [gas_m.get(m - pd.DateOffset(years=1)) for m in months],
})
peak = base.loc[base["petrol a year earlier ($/gal)"].idxmax()]
st.info(
    f"**The base effect.** CPI compares with a year earlier. Petrol jumped when the war began, peaking near "
    f"${peak['petrol a year earlier ($/gal)']:.2f} a gallon a year before {peak['month']}. As those months drop out of the "
    f"comparison, headline CPI falls mechanically, even if oil stays where it is. Today petrol is ${info['gas_now']:.2f}. "
    "This is arithmetic you can see months ahead: the slowest, most predictable part of the chain.",
    icon=":material/history:",
)

# ---- Fed and 2-year ----
meetings = list(market["meeting"])
market_path = [float(x) for x in market["market expects (%)"]]
start = float(us["DFEDTARU"].iloc[-1])
two_now = float(us["DGS2"].iloc[-1])

rows = []
paths = {}
for n in names:
    gauge = []
    for mtg in meetings:
        head = cpi_known_at(mtg, path, n, last, info["headline_now"])
        gauge.append(blend * head + (1 - blend) * info["core_now"])
    p = fed_path(meetings, gauge, start, hike_at, cut_at)
    paths[n] = p
    rows.append({"path": n, "odds": probs[n], "rate after last meeting": p[-1],
                 "2y fair": two_year_fair(p, two_now, market_path)})
wpath = [sum(paths[n][i] * probs[n] for n in names) for i in range(len(meetings))]
rows.append({"path": "Probability-weighted", "odds": 1.0, "rate after last meeting": wpath[-1],
             "2y fair": two_year_fair(wpath, two_now, market_path)})
rows.append({"path": "Market", "odds": None, "rate after last meeting": market_path[-1], "2y fair": two_now})
res = pd.DataFrame(rows)
res["vs market (bp)"] = (res["2y fair"] - two_now) * 100

st.subheader("2. The Fed and the 2-year yield")
with st.container(horizontal=True):
    st.metric("Fed upper bound now", f"{start:.2f}%", border=True)
    st.metric("2-year yield now", f"{two_now:.2f}%", border=True)
    st.metric("Your chain: 2-year fair", f"{res.iloc[-2]['2y fair']:.2f}%",
              delta=f"{res.iloc[-2]['vs market (bp)']:+.0f} bp vs market", delta_color="off", border=True)

rate_chart = pd.DataFrame({"meeting": [m.strftime("%d %b %Y") for m in meetings], "Market": market_path,
                           **{n: paths[n] for n in names}, "Probability-weighted": wpath})
st.echarts_chart(
    {
        "dataset": {"source": rate_chart.round(3)},
        "legend": {},
        "tooltip": {"trigger": "axis", "valueFormatter": "%.2f%%"},
        "xAxis": {"type": "category"},
        "yAxis": {"type": "value", "scale": True, "name": "Fed upper bound, %"},
        "series": [{"type": "line", "step": "end", "name": c, "encode": {"x": "meeting", "y": c},
                    "lineStyle": {"width": 3 if c == "Market" else 2, "type": "dashed" if c == "Probability-weighted" else "solid"}}
                   for c in ["Market", *names, "Probability-weighted"]],
    },
    alt="Fed rate path the market prices versus the path each oil scenario implies",
    height=300,
)
st.dataframe(
    res, hide_index=True,
    column_config={
        "odds": st.column_config.NumberColumn("Odds", format="percent"),
        "rate after last meeting": st.column_config.NumberColumn("Fed rate by mid-2027", format="%.2f%%"),
        "2y fair": st.column_config.NumberColumn("2-year fair value", format="%.2f%%"),
        "vs market (bp)": st.column_config.NumberColumn("vs today's 2-year (bp)", format="%+.0f"),
    },
    alt="Fed rate by mid-2027 and 2-year yield fair value for each oil path, compared with the market",
)

gap = res.iloc[-2]["vs market (bp)"]
st.subheader("3. Where is the slow edge?")
if abs(gap) < 10:
    st.info(f"Your chain and the market agree within {abs(gap):.0f} bp on the 2-year. No clear edge.", icon=":material/balance:")
elif gap < 0:
    st.success(
        f"Your chain says the 2-year should be **{-gap:.0f} bp lower** than today: the market prices more hiking than "
        "your oil odds justify. If you are right: short-term Treasuries rally (prices up), the dollar softens around "
        "CPI releases and Fed meetings.", icon=":material/trending_down:")
else:
    st.warning(
        f"Your chain says the 2-year should be **{gap:.0f} bp higher**: the market prices less hiking than your oil odds "
        "imply. If you are right: short-term Treasuries fall, the dollar firms.", icon=":material/trending_up:")
st.caption(
    "How to express it, if a tested rule allows: 2-year Treasury ETFs or futures, SOFR/Fed funds futures or options, "
    "or the FX reaction on CPI day (see the US CPI Day app). A 2-year bond moves about 1.9% in price per 1 point of yield."
)

with st.expander("How the chain works and its limits", icon=":material/info:"):
    st.markdown(
        f"- **Petrol** follows crude with a {lag}-month lag: each $1/bbl moves petrol by about {pass_through:.2f} × $1/42 a gallon.\n"
        f"- **Headline CPI** = non-energy inflation (calibrated so {info['last_cpi_month']:%b %Y} matches the actual "
        f"{info['headline_now']:.1f}%) + petrol's {w_gas:.1%} weight × petrol's yearly change. Other energy "
        "(electricity, gas) is ignored.\n"
        "- **The Fed** hikes 25 bp at a meeting if its gauge (a blend of core and the latest released headline CPI) is at or "
        "above the hike level, cuts at or below the cut level, otherwise holds. Real Fed decisions weigh much more.\n"
        "- **2-year fair value** = average expected policy rate over two years + a term premium set so the market path gives "
        "today's yield.\n"
        "- Core inflation, food, rents, wages and tariffs are held flat. The market may be pricing hikes for exactly those "
        "reasons, so a gap here is a question to investigate, not proof of an edge.\n"
        "- Rules of thumb, not a tested edge. Under your rules, log it in the forward log before trading. Research, not "
        "investment advice."
    )
