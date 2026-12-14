"""Oil -> petrol -> US CPI -> Fed -> 2-year yield chain for the scenario paths. Rules of thumb, not a model."""

import datetime as dt

import pandas as pd

from scenarios import build_paths

GAL_PER_BBL = 42


def fred(series: str, start: str = "2024-01-01") -> pd.Series:
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}&cosd={start}"
    d = pd.read_csv(url)
    d.columns = ["date", "value"]
    d["date"] = pd.to_datetime(d["date"])
    d["value"] = pd.to_numeric(d["value"], errors="coerce")
    return d.dropna().set_index("date")["value"]


def brent_monthly(spec: dict, price_now: float) -> pd.DataFrame:
    """Monthly average Brent per scenario; months after the last point hold the final value."""
    df = build_paths(spec)
    names = [s["name"] for s in spec["scenarios"]]
    m = df[names].resample("MS").mean()
    return m


def project(
    spec: dict,
    price_now: float,
    gas_hist: pd.Series,
    cpi: pd.Series,
    core: pd.Series,
    months: list[pd.Timestamp],
    w_gas: float,
    pass_through: float,
    lag: int,
    ex_energy_drift: float,
) -> tuple[pd.DataFrame, dict]:
    """Headline CPI year-on-year by month and scenario."""
    gas_m = gas_hist.resample("MS").mean()
    last_cpi = cpi.index[-1]
    headline_now = (cpi.iloc[-1] / cpi.loc[last_cpi - pd.DateOffset(years=1)] - 1) * 100
    core_now = (core.iloc[-1] / core.loc[core.index[-1] - pd.DateOffset(years=1)] - 1) * 100
    gas_yoy_now = (gas_m.loc[last_cpi] / gas_m.loc[last_cpi - pd.DateOffset(years=1)] - 1) * 100
    ex_energy = headline_now - w_gas * gas_yoy_now
    gas_now = float(gas_hist.iloc[-1])

    brent = brent_monthly(spec, price_now)
    names = [s["name"] for s in spec["scenarios"]]
    rows = []
    for i, m in enumerate(months):
        src = m - pd.DateOffset(months=lag)
        year_ago = m - pd.DateOffset(years=1)
        base_gas = gas_m.get(year_ago)
        row = {"month": m}
        for n in names:
            b = brent[n].get(src, price_now if src <= brent.index[0] else brent[n].iloc[-1])
            if pd.isna(b):
                b = price_now
            gas = gas_now + pass_through * (b - price_now) / GAL_PER_BBL
            gas_yoy = (gas / base_gas - 1) * 100 if base_gas else 0.0
            row[n] = ex_energy + ex_energy_drift * (i + 1) + w_gas * gas_yoy
            row[f"{n} petrol"] = gas
        rows.append(row)
    out = pd.DataFrame(rows).set_index("month")
    info = {
        "last_cpi_month": last_cpi,
        "headline_now": headline_now,
        "core_now": core_now,
        "gas_yoy_now": gas_yoy_now,
        "ex_energy": ex_energy,
        "gas_now": gas_now,
        "gas_date": gas_hist.index[-1],
    }
    return out, info


def cpi_known_at(meeting: dt.date, cpi_path: pd.DataFrame, name: str, last_actual: pd.Timestamp, actual: float) -> float:
    """Latest headline CPI released before a meeting (a month's CPI comes out around the 12th of the next month)."""
    best = actual
    for m in cpi_path.index:
        release = (m + pd.DateOffset(months=1)).replace(day=12)
        if m > last_actual and release.date() < meeting:
            best = float(cpi_path.loc[m, name])
    return best


def fed_path(meetings: list[dt.date], gauge: list[float], start_rate: float, hike_at: float, cut_at: float) -> list[float]:
    rate, out = start_rate, []
    for g in gauge:
        if g >= hike_at:
            rate += 0.25
        elif g <= cut_at:
            rate -= 0.25
        out.append(rate)
    return out


def two_year_fair(path: list[float], two_year_now: float, market_path: list[float], horizon_months: int = 24) -> float:
    """2-year yield ~ average expected policy rate over two years + a term premium calibrated to the market path."""
    def avg(p: list[float]) -> float:
        # the listed meetings cover roughly the first 6 months; the final rate is held for the rest
        held = horizon_months - len(p)
        return (sum(p) + p[-1] * held) / horizon_months

    premium = two_year_now - avg(market_path)
    return avg(path) + premium
