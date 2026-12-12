"""Shared logic for Project The Forced Hand: scoring, verdicts, sealing, data loading."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent
DATA = ROOT / "data"
DOCS = ROOT / "docs"

TESTED_RULES = [
    "None (untested idea)",
    "Event Book A1 (first move of a new central-bank cycle)",
    "Event Book B1 (oil shock: follow lost supply, fade no loss)",
    "COT book",
]

LOG_COLUMNS = [
    "sealed_utc", "candidate", "market", "direction", "forced_actor", "reason_to_last",
    "kill_switch", "trigger", "priced_pct", "q_named_actor", "q_must_trade", "q_ongoing",
    "q_unpriced", "q_visible", "rule_can_change", "tested_rule", "score", "pressure", "verdict",
    "seal_hash", "outcome", "outcome_date", "outcome_note",
]

PRE_OUTCOME_FIELDS = LOG_COLUMNS[: LOG_COLUMNS.index("seal_hash")]


@dataclass
class Assessment:
    named_actor: bool
    must_trade: bool
    ongoing: bool
    unpriced: bool
    visible: bool
    has_kill_switch: bool
    priced_pct: int
    rule_can_change: bool
    tested_rule: str
    flow: int = 3
    depth: int = 3

    @property
    def score(self) -> int:
        return sum([self.named_actor, self.must_trade, self.ongoing, self.unpriced, self.visible])

    @property
    def forced_factor(self) -> bool:
        return self.named_actor and self.must_trade

    @property
    def reason_to_last(self) -> bool:
        return self.ongoing and self.has_kill_switch

    @property
    def pressure(self) -> float:
        """Relative pressure from the theory: F x (1 - priced share) / D (0 to 5)."""
        return round(self.flow * (1 - self.priced_pct / 100) / self.depth, 2)


def verdict(a: Assessment) -> tuple[str, str, str]:
    """Return (label, explanation, kind) where kind is success / info / warning / error."""
    if a.priced_pct >= 80:
        return ("TRAP: already priced",
                "At least 80% priced. Law 2: only the unpriced part pays. Do not trade it.", "error")
    if not a.forced_factor:
        return ("STORY: no forced factor",
                "Nobody named is forced to trade whatever the price. Big moves without a forced actor are stories.",
                "warning")
    if not a.reason_to_last:
        return ("TOO FAST: no visible reason to last",
                "Someone is forced, but nothing shows the pressure lasting weeks, or no kill switch is named. "
                "These moves (liquidations, one-day sanctions) are over before retail can act.", "warning")
    if a.score >= 4 and not a.tested_rule.startswith("None"):
        note = " Watch the rule-change risk: a mandate or tariff can be rewritten." if a.rule_can_change else ""
        return ("TRADE CANDIDATE via the tested book",
                f"Both parts pass and a tested rule exists ({a.tested_rule.split(' (')[0]}). "
                "Use that book's frozen entry, stop, exit and risk. Nothing else." + note, "success")
    if a.score >= 4:
        return ("FORWARD-LOG (paper only)",
                "Both parts pass but no tested rule covers it. Log it sealed and track it as a paper trade.", "info")
    if a.score == 3:
        return ("LOG ONLY", "A partial forced hand. Record it and see how it plays out.", "info")
    return ("STORY", "Score 0-2. Not a forced hand.", "warning")


def seal(row: dict) -> str:
    payload = json.dumps({k: str(row.get(k, "")) for k in PRE_OUTCOME_FIELDS}, sort_keys=True)
    return hashlib.sha256(payload.encode()).hexdigest()[:16]


def check_seal(row: pd.Series) -> bool:
    return seal(row.to_dict()) == str(row.get("seal_hash", ""))


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def empty_log() -> pd.DataFrame:
    return pd.DataFrame({c: pd.Series(dtype="string") for c in LOG_COLUMNS})


@st.cache_data
def load_catalogue() -> pd.DataFrame:
    return pd.read_csv(DATA / "catalogue.csv")


@st.cache_data
def load_watch() -> pd.DataFrame:
    return pd.read_csv(DATA / "watch_2027.csv")


@st.cache_data
def load_watch_updates() -> pd.DataFrame:
    return pd.read_csv(DATA / "watch_updates.csv")


@st.cache_data
def load_doc(name: str) -> str:
    return (DOCS / name).read_text(encoding="utf-8")
