import datetime as dt
import math

import pandas as pd
import streamlit as st

from forced_hand import DOCS
from options_math import GRID, breakeven_odds, density, evaluate, path_stats, payoff
from scenarios import implied_odds, live_price, load_scenarios, units

specs = sorted((DOCS / "cases").glob("*.json"), reverse=True)
if not specs:
    st.info("No live case with scenario paths yet.", icon=":material/inbox:")
    st.stop()
choice = st.selectbox("Case", specs, format_func=lambda p: p.stem, key="ol_case",
                      help="Newest first. Each case brings its own paths, prices and units.")
spec = load_scenarios(str(choice))
u = units(spec)
sym, per, asset = u["sym"], u["per"], u["name"]
names = [s["name"] for s in spec["scenarios"]]
ends = {s["name"]: s["points"][-1][1] for s in spec["scenarios"]}
low, mid, high = sorted(names, key=ends.get)

st.header("Options lab")
st.markdown(
    "Price an option structure on a case's paths. It shows what the trade is worth **under your odds** "
    "and **under the odds the market implies**, and what odds of the tail path you need to be right about."
)
st.caption(f"Paths as of {spec['as_of']} · {spec['instrument']}")

live = live_price(spec["ticker"])
price, price_note = live if live else (spec["fallback_price"], spec.get("fallback_note", "fallback price"))

# ---- Structure ----
st.subheader("1. The structure")
kind = st.segmented_control(
    "Structure", ["Call spread", "Put spread", "Call", "Put", "Strangle"], default="Call spread", required=True, key="ol_kind"
)
c1, c2, c3, c4 = st.columns(4)
defaults = u.get("option_defaults") or {"Call spread": (95.0, 110.0), "Put spread": (70.0, 80.0), "Call": (95.0, 0.0),
                                        "Put": (75.0, 0.0), "Strangle": (75.0, 95.0)}
d1, d2 = (float(x) for x in defaults[kind])
ck = choice.stem
labels = {
    "Call spread": ("Buy call at", "Sell call at"),
    "Put spread": ("Sell put at", "Buy put at"),
    "Call": ("Call strike", None),
    "Put": ("Put strike", None),
    "Strangle": ("Put strike", "Call strike"),
}
l1, l2 = labels[kind]
k1 = c1.number_input(l1, min_value=1.0, value=d1, step=1.0, key=f"ol_k1_{ck}_{kind}")
k2 = c2.number_input(l2, min_value=1.0, value=d2, step=1.0, key=f"ol_k2_{ck}_{kind}") if l2 else 0.0
premium = c3.number_input(
    f"Premium paid ({per})", min_value=0.01, value=float(u.get("premium_default", 2.0)), step=0.05,
    key=f"ol_prem_{ck}_{kind}",
    help="Use the price your broker quotes. The default is only an example.",
)
expiry = c4.date_input("Expiry", value=dt.date(2027, 3, 31), min_value=dt.date.today(), key="ol_expiry")

if kind in ("Call spread", "Put spread", "Strangle") and k2 <= k1:
    st.error("The second strike must be above the first.")
    st.stop()

last_point = pd.Timestamp(max(p[0] for s in spec["scenarios"] for p in s["points"])).date()
if expiry > last_point:
    st.caption(f"The paths end on {last_point:%d %b %Y}; after that the lab holds each path at its final range.")

# ---- Odds ----
st.subheader("2. The odds")
o1, o2 = st.columns(2)
with o1:
    st.markdown("**My odds** (from the case; adjust if you disagree)")
    my = {}
    for n in names:
        default = next(s["prob"] for s in spec["scenarios"] if s["name"] == n)
        my[n] = st.slider(n, 0, 100, int(round(default * 100)), key=f"ol_p_{ck}_{n}") / 100
    total = sum(my.values())
    if abs(total - 1) > 0.001:
        st.warning(f"Your odds add up to {total:.0%}; they are rescaled to 100%.")
        my = {n: v / total for n, v in my.items()} if total else my
with o2:
    st.markdown("**Market-implied odds**")
    mkt = implied_odds(spec, price, my[mid])
    if mkt:
        st.table(
            pd.DataFrame({"path": list(mkt), "odds": [f"{v:.0%}" for v in mkt.values()]}),
            hide_index=True,
            alt="Path odds that make today's price a fair bet, holding the middle path fixed",
        )
        st.caption(f"Odds that make today's {sym}{price:.2f} the probability-weighted end price, holding {mid} at your {my[mid]:.0%}. {price_note}.")
    else:
        st.caption("No valid market-implied split at this price and middle-path odds. "
                   + u.get("implied_note", "The price sits outside what the paths can average to."))

# ---- Valuation ----
stats = path_stats(spec, expiry)
value = payoff(kind, k1, k2)
mine = evaluate(density(stats, my), value, premium)
market = evaluate(density(stats, mkt), value, premium) if mkt else None
max_value = float(value.max())

st.subheader("3. Is it worth it?")
with st.container(horizontal=True):
    st.metric(f"Max loss ({per})", f"{premium:.2f}", border=True)
    st.metric(f"Max gain ({per})", "Unlimited" if kind in ("Call", "Strangle") else f"{max_value - premium:.2f}", border=True)
    st.metric("Expected profit, my odds", f"{mine['ev']:+.2f}", border=True,
              help="Average profit per unit at expiry across the paths, weighted by your odds")
    if market:
        st.metric("Expected profit, market odds", f"{market['ev']:+.2f}", border=True)
    st.metric("Chance of any profit, my odds", f"{mine['p_profit']:.0%}", border=True)

tail, other = (high, low) if kind in ("Call", "Call spread") else (low, high)
if kind in ("Call", "Call spread", "Put", "Put spread"):
    be = breakeven_odds(stats, my, value, premium, tail, mid, other)
    if be is None:
        rest = 1 - my[mid]
        zero_tail = evaluate(density(stats, {mid: my[mid], other: rest, tail: 0.0}), value, premium)["ev"]
        if zero_tail > 0:
            st.success(f"With {mid} at {my[mid]:.0%}, this trade shows a profit **whatever odds you give {tail}**: the "
                       f"{mid} path alone covers the premium. Check the premium is a real broker quote.", icon=":material/check_circle:")
        else:
            st.info(f"With {mid} at {my[mid]:.0%}, no {tail} probability makes this trade break even.", icon=":material/info:")
    else:
        verdict = "worth it on your view" if my[tail] > be else "not worth it on your view"
        line = f"This trade breaks even if **{tail}** has a **{be:.0%}** chance. You say **{my[tail]:.0%}**"
        line += f", the market implies **{mkt[tail]:.0%}**" if mkt else ""
        st.markdown(line + f". So it is **{verdict}**.")

# ---- Charts ----
st.subheader("Payoff at expiry")
lo_all = min(p[2] for s in spec["scenarios"] for p in s["points"])
hi_all = max(p[3] for s in spec["scenarios"] for p in s["points"])
pad = (hi_all - lo_all) * 0.25
x_min, x_max = math.floor(lo_all - pad), math.ceil(hi_all + pad)
grid = pd.DataFrame({"brent": GRID, "profit": value - premium})
grid = grid[(grid["brent"] >= x_min) & (grid["brent"] <= x_max)]
payoff_opt = {
    "dataset": {"source": grid.round(2)},
    "tooltip": {"trigger": "axis", "valueFormatter": "%.2f"},
    "xAxis": {"type": "value", "name": f"{asset} at expiry", "min": x_min, "max": x_max},
    "yAxis": {"type": "value", "name": f"Profit ({per})"},
    "series": [{
        "type": "line", "name": "Profit", "showSymbol": False, "lineStyle": {"width": 2},
        "encode": {"x": "brent", "y": "profit"},
        "markLine": {"symbol": "none", "label": {"formatter": "{b}"},
                     "data": [{"name": f"Now {sym}{price:.2f}", "xAxis": round(price, 2)}, {"name": "Break-even", "yAxis": 0}]},
    }],
}
st.echarts_chart(payoff_opt, alt=f"{kind} profit at expiry on {asset}: the most it can lose is the {premium:.2f} premium", height=320)

st.subheader(f"Where {asset} could be at expiry")
dist = pd.DataFrame({"brent": GRID, "My odds": density(stats, my) * 100})
if mkt:
    dist["Market odds"] = density(stats, mkt) * 100
dist = dist[(dist["brent"] >= x_min) & (dist["brent"] <= x_max)]
dist_series = [{"type": "line", "name": c, "showSymbol": False, "lineStyle": {"width": 2},
                "areaStyle": {"opacity": 0.12}, "encode": {"x": "brent", "y": c}} for c in dist.columns[1:]]
strikes = [{"name": f"Strike {sym}{k:g}", "xAxis": k} for k in (k1, k2) if k]
dist_series[0]["markLine"] = {"symbol": "none", "label": {"formatter": "{b}"}, "data": strikes}
st.echarts_chart(
    {
        "dataset": {"source": dist.round(4)},
        "legend": {"data": list(dist.columns[1:])},
        "tooltip": {"trigger": "axis", "valueFormatter": "%.3f%%"},
        "xAxis": {"type": "value", "name": f"{asset} at expiry", "min": x_min, "max": x_max},
        "yAxis": {"type": "value", "name": "Chance per 0.25 step (%)"},
        "series": dist_series,
    },
    alt=f"Probability of each {asset} price at expiry under my odds versus the market's, with the strikes marked",
    height=320,
)

# ---- Sizing ----
st.subheader("4. Can my account carry it?")
s1, s2, s3 = st.columns(3)
contract = s1.selectbox(
    f"Contract size ({u['size_word']})", u["contracts"], key=f"ol_contract_{ck}", help=u["contract_help"],
    format_func=lambda x: f"{x:,}",
)
account = s2.number_input("Account size ($)", min_value=0.0, value=150.0, step=50.0, key="ol_account")
risk_pct = s3.slider("Max risk per idea (%)", 0.5, 5.0, 3.0, 0.5, key="ol_risk")
cost = premium * contract / (price if u["money_divisor_is_price"] else 1)
budget = account * risk_pct / 100
n = math.floor(budget / cost) if cost else 0
with st.container(horizontal=True):
    st.metric("Cost of one contract", f"${cost:,.0f}", border=True)
    st.metric("My risk budget", f"${budget:,.0f}", border=True)
    st.metric("Contracts allowed", n, border=True)
if n == 0:
    st.warning(
        f"One contract risks ${cost:,.0f}, more than your ${budget:,.0f} budget. Paper-trade this in your forward log "
        "until your capital allows it.",
        icon=":material/edit_note:",
    )

with st.expander("How the lab works and its limits", icon=":material/info:"):
    st.markdown(
        "- Each path's price at expiry is treated as a bell curve centred on the path's middle, with its low and high "
        "as the 10th and 90th percentiles. The three curves are blended by the odds.\n"
        "- **Market odds** are the split that makes the probability-weighted end price equal today's price, holding the "
        "middle path fixed. They ignore risk premia and option-market volatility.\n"
        "- Values are **at expiry only**. Before expiry an option's price also depends on time left and implied volatility.\n"
        "- The paths are judgment, not a model. Use the lab to compare views, not as a price.\n"
        "- Under your rules, trade only Event Book triggers. Research, not investment advice."
    )
