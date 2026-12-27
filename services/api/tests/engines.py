"""Both engines in a row, as the app runs them: birth details to a calculated profile, then to a prediction."""
import json
from functools import lru_cache

from app.domains.interpretation import engine
from app.domains.profile.moving import planets_on
from app.domains.profile.profile import build_profile


@lru_cache(maxsize=None)
def _saved(birth, allow_draft_rules):
    # Through JSON, because the prediction engine reads a profile back from the database.
    return json.dumps(build_profile(birth, "Hyderabad", allow_draft_rules))


def request_for(birth, as_of, allow_draft_rules):
    return engine.request_from(json.loads(_saved(birth, allow_draft_rules)), planets_on(as_of), as_of, allow_draft_rules)


def predict(birth, as_of, allow_draft_rules):
    return engine.predict(json.loads(_saved(birth, allow_draft_rules)), planets_on(as_of), as_of, allow_draft_rules)
