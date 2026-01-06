import json
import os
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Literal

SentenceType = Literal["Concurrent", "Consecutive", "Aggregate", "Not sure", ""]

# ----------------------------
# Load/Save JSON
# ----------------------------
def load_user_data(filepath: str = "user_data.json") -> Dict[str, Any]:
    current_dir = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(current_dir, filepath)
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_user_data(data: Dict[str, Any], filepath: str = "user_data.json") -> None:
    current_dir = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(current_dir, filepath)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

# ----------------------------
# Duration helpers
# ----------------------------
@dataclass(frozen=True)
class Duration:
    years: int = 0
    months: int = 0
    days: int = 0

    def normalized(self) -> "Duration":
        y, m, d = self.years, self.months, self.days

        # simplification: 30-day months
        if d >= 30:
            m += d // 30
            d %= 30

        if m >= 12:
            y += m // 12
            m %= 12

        # prevent negatives after subtraction
        if y < 0 or m < 0 or d < 0:
            return Duration(0, 0, 0)

        return Duration(y, m, d)

    def to_days_approx(self) -> int:
        return self.years * 365 + self.months * 30 + self.days

    @staticmethod
    def from_days_approx(days: int) -> "Duration":
        if days <= 0:
            return Duration(0, 0, 0)
        years = days // 365
        days %= 365
        months = days // 30
        days %= 30
        return Duration(years, months, days).normalized()

def _to_int(x: Any) -> int:
    if x is None:
        return 0
    if isinstance(x, int):
        return x
    s = str(x).strip()
    return int(s) if s.isdigit() else 0

def parse_duration(d: Dict[str, Any]) -> Duration:
    return Duration(
        years=_to_int(d.get("years")),
        months=_to_int(d.get("months")),
        days=_to_int(d.get("days")),
    ).normalized()

def extract_offense_sentences(offenses: List[Dict[str, Any]]) -> List[Duration]:
    return [parse_duration(o.get("sentence", {})) for o in (offenses or [])]

def extract_offense_parole_periods(offenses: List[Dict[str, Any]]) -> List[Duration]:
    """
    Collects court-set non-parole periods (NPP) that the user entered.
    Only includes offenses where 'parole' is a dict (not None).
    """
    out: List[Duration] = []
    for o in (offenses or []):
        p = o.get("parole")
        if isinstance(p, dict):
            out.append(parse_duration(p))
    return out

def required_npp_by_sentence_type(
    sentence_type: SentenceType,
    snpp_offenses: List[Dict[str, Any]],
    nonsnpp_offenses: List[Dict[str, Any]],
) -> Optional[Duration]:
    """
    Returns the time until parole eligibility (required NPP) based on court-set NPP inputs.
    If user did not enter any NPP, returns None (unknown).
    """
    periods = extract_offense_parole_periods((snpp_offenses or []) + (nonsnpp_offenses or []))
    if not periods:
        return None

    st = (sentence_type or "").strip()

    if st == "Concurrent":
        return max(periods, key=lambda d: d.to_days_approx()).normalized()

    if st == "Consecutive":
        total_days = sum(d.to_days_approx() for d in periods)
        return Duration.from_days_approx(total_days)

    # Aggregate / Not sure / blank: conservative default
    return max(periods, key=lambda d: d.to_days_approx()).normalized()

# ----------------------------
# TES logic split by type
# ----------------------------
def tes_concurrent(snpp_offenses: List[Dict[str, Any]], nonsnpp_offenses: List[Dict[str, Any]]) -> Duration:
    durations = extract_offense_sentences((snpp_offenses or []) + (nonsnpp_offenses or []))
    if not durations:
        return Duration(0, 0, 0)
    return max(durations, key=lambda d: d.to_days_approx()).normalized()

def tes_consecutive(snpp_offenses: List[Dict[str, Any]], nonsnpp_offenses: List[Dict[str, Any]]) -> Duration:
    durations = extract_offense_sentences((snpp_offenses or []) + (nonsnpp_offenses or []))
    total_days = sum(d.to_days_approx() for d in durations)
    return Duration.from_days_approx(total_days)

def tes_aggregate(aggregate_total_sentence: Optional[Dict[str, Any]]) -> Duration:
    if not aggregate_total_sentence:
        raise ValueError(
            "Aggregate selected, but no aggregate_total_sentence provided. "
            "Collect ONE overall aggregate head sentence (years/months/days)."
        )
    return parse_duration(aggregate_total_sentence)

def compute_tes(
    sentence_type: SentenceType,
    snpp_offenses: List[Dict[str, Any]],
    nonsnpp_offenses: List[Dict[str, Any]],
    aggregate_total_sentence: Optional[Dict[str, Any]] = None,
) -> Duration:
    st = (sentence_type or "").strip()

    if st == "Concurrent":
        return tes_concurrent(snpp_offenses, nonsnpp_offenses)
    if st == "Consecutive":
        return tes_consecutive(snpp_offenses, nonsnpp_offenses)
    if st == "Aggregate":
        return tes_aggregate(aggregate_total_sentence)

    # Not sure / blank: conservative default (sum)
    return tes_consecutive(snpp_offenses, nonsnpp_offenses)

# ----------------------------
# Remaining time = TES - time_served
# ----------------------------
def subtract_time_served(tes: Duration, time_served: Dict[str, Any]) -> Dict[str, Any]:
    served = parse_duration(time_served)
    remaining_days = tes.to_days_approx() - served.to_days_approx()
    remaining = Duration.from_days_approx(remaining_days)

    return {
        "remaining": {"years": remaining.years, "months": remaining.months, "days": remaining.days},
        "days_remaining": max(0, remaining_days),
    }

# ----------------------------
# MAIN entry point (call this from loading_screen.py)
# ----------------------------
def calculate_all(user_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Returns a dict you can store under user_data["results"].
    """
    if user_data is None:
        user_data = load_user_data()

    inputs = user_data.get("inputs", {})
    snpp_offenses = inputs.get("snpp_offenses", [])
    nonsnpp_offenses = inputs.get("nonsnpp_offenses", [])

    sentence_type = user_data.get("sentence_type", "")
    time_served = user_data.get("time_served", {"years": 0, "months": 0, "days": 0})

    aggregate_total_sentence = user_data.get("aggregate_total_sentence")  # optional (only if you add UI later)

    tes = compute_tes(sentence_type, snpp_offenses, nonsnpp_offenses, aggregate_total_sentence)

    remaining_info = subtract_time_served(tes, time_served)
    
     # ---- Parole eligibility (based on court-set NPP fields user entered) ----
    required_npp = required_npp_by_sentence_type(sentence_type, snpp_offenses, nonsnpp_offenses)
    # --- WORST CASE DEFAULT ---
    # # If the user entered no court-set NPP at all, assume worst case:
    # # parole eligibility only at end of TES.
    if required_npp is None:
        required_npp = tes

    served_days = parse_duration(time_served).to_days_approx()
    required_days = required_npp.to_days_approx() if required_npp else None

    parole_eligible = (served_days >= required_days) if isinstance(required_days, int) else None

    return {
    "sentence_type": sentence_type,
    "time_served": time_served,
    "tes": {"years": tes.years, "months": tes.months, "days": tes.days},
    **remaining_info,

    # Parole eligibility (NEW)
    "required_npp": (
        {
            "years": required_npp.years,
            "months": required_npp.months,
            "days": required_npp.days,
        }
        if required_npp else None
    ),
    "parole_eligible": parole_eligible,  # True / False / None
}

