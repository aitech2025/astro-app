"""Print a reading for one person. Nothing is saved.

python -m app.cli --name Asha --date 1990-01-01 --time 12:00 --place "Hyderabad, Telangana"
Leave out --time if it is not known. Add --evidence for reviewers, to see how each method answered, or
--vedic-profile for the full Vedic profile instead of a reading.
"""
import argparse
from datetime import date, datetime, time, timezone

from app.domains.astronomy.birth import BirthInput
from app.domains.interpretation.engine import predict
from app.domains.interpretation.report import render, render_evidence
from app.domains.places.search import search_places
from app.domains.profile.moving import planets_on
from app.domains.profile.profile import build_profile
from app.domains.profile.report import render as render_profile


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--name", required=True)
    parser.add_argument("--date", required=True, type=date.fromisoformat)
    parser.add_argument("--time", type=time.fromisoformat)
    parser.add_argument("--uncertainty", type=int, help="minutes either side, if the time is approximate")
    parser.add_argument("--place", required=True)
    parser.add_argument("--as-of", type=date.fromisoformat, help="defaults to today")
    parser.add_argument("--vedic-profile", action="store_true", help="print the Vedic profile")
    parser.add_argument("--evidence", action="store_true", help="show each method, rule and source")
    args = parser.parse_args()

    if args.uncertainty is not None and args.time is None:
        parser.error("--uncertainty needs --time.")
    found = search_places(args.place, limit=5)
    if not found:
        parser.error(f"No place found for {args.place!r}. Try the nearest town.")
    place = found[0]
    if len(found) > 1:
        print("Using", place.label, "- other matches:", "; ".join(p.label for p in found[1:]), "\n")
    precision = "unknown" if args.time is None else "approximate" if args.uncertainty else "exact"
    birth = BirthInput(args.date, args.time, precision, args.uncertainty, None,
                       place.latitude, place.longitude, place.iana_timezone)
    as_of = datetime.combine(args.as_of or datetime.now(timezone.utc).date(), time(0), timezone.utc)
    profile = build_profile(birth, place.label, allow_draft_rules=True)
    if args.vedic_profile:
        print(render_profile(args.name, profile, as_of))
        return
    result = predict(profile, planets_on(as_of), as_of, allow_draft_rules=True)
    when = f"{args.date:%d %B %Y}" + (f" at {args.time:%H:%M}" if args.time else ", time not known")
    print((render_evidence if args.evidence else render)(args.name, when, place.label, result))


if __name__ == "__main__":
    main()
