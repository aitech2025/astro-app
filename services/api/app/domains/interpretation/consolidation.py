"""Consolidated prediction policy 0.1, section 5. See product/CONSOLIDATED-PREDICTION-POLICY.md."""
from dataclasses import dataclass

POLICY_VERSION = "0.1"
SYSTEMS = ("parashari", "kp", "prashna")


@dataclass(frozen=True)
class Consolidated:
    label: str
    outcome: str | None
    answered: int


def consolidate(conclusions: dict[str, str]) -> Consolidated:
    if set(conclusions) != set(SYSTEMS):
        raise ValueError("Every system must be listed, including those that abstained.")
    if set(conclusions.values()) - {"supportive", "mixed", "cautionary", "abstained"}:
        raise ValueError("Unknown conclusion.")
    given = [c for c in conclusions.values() if c != "abstained"]
    count = len(given)
    if not given:
        return Consolidated("No prediction", None, 0)
    if count == 1:
        return Consolidated("One system only", given[0], 1)
    if "supportive" in given and "cautionary" in given:
        return Consolidated("Systems differ", "mixed", count)
    if len(set(given)) == 1:
        return Consolidated("Systems agree", given[0], count)
    leaning = next(c for c in given if c != "mixed")
    outcome = leaning if given.count(leaning) > given.count("mixed") else "mixed"
    return Consolidated("Partly agree", outcome, count)
