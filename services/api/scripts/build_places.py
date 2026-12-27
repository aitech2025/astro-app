"""Rebuild app/domains/places/places.tsv.gz from GeoNames data (CC BY 4.0).

Usage: pip install geonamescache==3.0.2 && python scripts/build_places.py
Keeps every Indian place over 5,000 people, and places over 15,000 people elsewhere.
"""
import gzip
import json
from importlib.resources import files
from pathlib import Path

INDIA_STATES = {
    "01": "Andaman and Nicobar Islands", "02": "Andhra Pradesh", "03": "Assam", "05": "Chandigarh",
    "07": "Delhi", "09": "Gujarat", "10": "Haryana", "11": "Himachal Pradesh",
    "12": "Jammu and Kashmir", "13": "Kerala", "14": "Lakshadweep", "16": "Maharashtra",
    "17": "Manipur", "18": "Meghalaya", "19": "Karnataka", "20": "Nagaland", "21": "Odisha",
    "22": "Puducherry", "23": "Punjab", "24": "Rajasthan", "25": "Tamil Nadu", "26": "Tripura",
    "28": "West Bengal", "29": "Sikkim", "30": "Arunachal Pradesh", "31": "Mizoram", "33": "Goa",
    "34": "Bihar", "35": "Madhya Pradesh", "36": "Uttar Pradesh", "37": "Chhattisgarh",
    "38": "Jharkhand", "39": "Uttarakhand", "40": "Telangana", "41": "Ladakh",
    "52": "Dadra and Nagar Haveli and Daman and Diu",
}
OUT = Path(__file__).resolve().parents[1] / "app/domains/places/places.tsv.gz"


def main() -> None:
    data = files("geonamescache") / "data"
    cities = json.loads((data / "cities5000.json").read_text(encoding="utf-8")).values()
    countries = json.loads((data / "countries.json").read_text(encoding="utf-8"))
    rows = []
    for c in cities:
        india = c["countrycode"] == "IN"
        if not india and c["population"] < 15000:
            continue
        region = INDIA_STATES.get(c["admin1code"], "") if india else (
            c["admin1code"] if c["countrycode"] == "US" else "")
        aliases = sorted({a for a in c["alternatenames"] if a.isascii() and len(a) > 3 and a != c["name"]})
        if not india:
            aliases = aliases if c["population"] >= 500_000 else []
        rows.append((c["geonameid"], c["name"], region, countries[c["countrycode"]]["name"],
                     c["latitude"], c["longitude"], c["timezone"], c["population"], "|".join(aliases)))
    rows.sort()
    body = "\n".join("\t".join(map(str, r)) for r in rows).encode()
    OUT.write_bytes(gzip.compress(body, 9, mtime=0))
    print(len(rows), "places,", OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
