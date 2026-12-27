"""Rule packs: declarative data with a small, closed set of conditions. No code is ever loaded."""
from functools import lru_cache
from importlib.resources import files
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.domains.astronomy.chart import SIGNS, Chart
from app.domains.astronomy.kp import KpChart

Planet = Literal["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
Reference = Literal["Lagna", "Moon", "Sun"]
House = Annotated[int, Field(ge=1, le=12)]
Topic = Literal["career", "money", "home", "learning", "others", "nature"]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class InHouse(_Strict):
    op: Literal["in_house"]
    planet: Planet
    houses: list[House] = Field(min_length=1)
    reference: Reference

    def holds(self, chart: Chart) -> bool:
        return chart.house(self.planet, self.reference) in self.houses


class InSign(_Strict):
    op: Literal["in_sign"]
    body: Planet | Literal["Lagna"]
    signs: list[Literal[SIGNS]] = Field(min_length=1)

    def holds(self, chart: Chart) -> bool:
        return SIGNS[chart.sign(self.body)] in self.signs


class HouseLordNavamsaLord(_Strict):
    """The lord of the navamsa occupied by the lord of a house."""

    op: Literal["house_lord_navamsa_lord"]
    house: House
    reference: Reference
    planet: Planet

    def holds(self, chart: Chart) -> bool:
        return chart.navamsa_lord(chart.lord_of_house(self.house, self.reference)) == self.planet


class CountInHouses(_Strict):
    op: Literal["count_in_houses"]
    planets: list[Planet] | Literal["benefics", "malefics"]
    houses: list[House] = Field(min_length=1)
    reference: Reference
    minimum: int = Field(ge=0, le=7)
    maximum: int = Field(ge=0, le=7)

    def holds(self, chart: Chart) -> bool:
        if self.planets == "benefics":
            planets = chart.benefics()
        elif self.planets == "malefics":
            planets = chart.malefics()
        else:
            planets = self.planets
        count = sum(chart.house(p, self.reference) in self.houses for p in planets)
        return self.minimum <= count <= self.maximum


class CuspSubLordSignifies(_Strict):
    """KP: the houses signified by the sub lord of a cusp.

    Position, star lord and sub lord all count (Astrology for Beginners, vol. 4, PDF pp. 867 and 886).
    """

    op: Literal["cusp_sub_lord_signifies"]
    cusp: House
    houses: list[House] = Field(min_length=1)
    match: Literal["any", "all", "none"]

    def holds(self, chart: KpChart) -> bool:
        decider = chart.cusp_lords[self.cusp].sub
        shared = (chart.star_level[decider] | chart.sub_level[decider]) & set(self.houses)
        if self.match == "all":
            return shared == set(self.houses)
        return bool(shared) == (self.match == "any")


class CuspSubLordMovesForward(_Strict):
    """KP: neither the sub lord of a cusp nor its star lord is retrograde."""

    op: Literal["cusp_sub_lord_moves_forward"]
    cusp: House
    value: bool

    def holds(self, chart: KpChart) -> bool:
        return chart.moves_forward(chart.cusp_lords[self.cusp].sub) == self.value


Condition = Annotated[InHouse | InSign | HouseLordNavamsaLord | CountInHouses
                      | CuspSubLordSignifies | CuspSubLordMovesForward, Field(discriminator="op")]
_OPERATORS = {
    "parashari": {"in_house", "in_sign", "house_lord_navamsa_lord", "count_in_houses"},
    "kp": {"cusp_sub_lord_signifies", "cusp_sub_lord_moves_forward"},
    "prashna": set(),
}


class Source(_Strict):
    source_id: str
    locator: str
    file: str
    # Left out for a source in copyright: the rule is then our own wording of its method.
    quote: str | None = Field(default=None, min_length=10)


class Rule(_Strict):
    rule_id: str = Field(pattern=r"^[A-Z0-9][A-Z0-9._-]+$")
    topics: list[Topic] = Field(min_length=1)
    # What the source says about the topic. "descriptive" gives a theme and no direction.
    direction: Literal["favourable", "cautionary", "mixed", "descriptive"]
    conditions: list[Condition] = Field(min_length=1)
    text: str
    # The planet whose sign strength scales the effect, following Brihat Jataka XX.11.
    scaled_by: Planet | None = None
    # A sub-period of this planet is when the source expects the effect.
    timing_planet: Planet | None = None
    source: Source

    def needs_rising_sign(self) -> bool:
        return any(getattr(c, "reference", None) == "Lagna" or getattr(c, "body", None) == "Lagna"
                   for c in self.conditions)


class PeriodRule(_Strict):
    """KP: a period can bring the matter when both of its planets signify these houses."""

    topic: Topic
    houses: list[House] = Field(min_length=1)
    source: Source


class RulePack(_Strict):
    pack_id: str
    version: str
    system: Literal["parashari", "kp", "prashna"]
    status: Literal["draft", "approved"]
    reviewed_by: list[str]
    note: str
    rules: list[Rule] = Field(min_length=1)
    periods: list[PeriodRule] = []

    @model_validator(mode="after")
    def _check(self) -> "RulePack":
        ids = [r.rule_id for r in self.rules]
        if len(ids) != len(set(ids)):
            raise ValueError("Rule IDs must be unique.")
        if {c.op for r in self.rules for c in r.conditions} - _OPERATORS[self.system]:
            raise ValueError("A rule uses a condition that belongs to another system.")
        if self.status == "approved" and not self.reviewed_by:
            raise ValueError("An approved pack must name its reviewer.")
        return self


@lru_cache(maxsize=None)
def load_pack(name: str) -> RulePack:
    return RulePack.model_validate_json((files("app") / "rule_packs" / f"{name}.json").read_bytes())
