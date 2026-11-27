"""Country shapes, place lookup and the map projection (Miller cylindrical)."""
import json
import math
import os
from functools import lru_cache

from .style import ASSETS

ALIASES = {
    "usa": "USA", "us": "USA", "u.s.": "USA", "united states": "USA", "america": "USA",
    "united states of america": "USA",
    "uk": "GBR", "u.k.": "GBR", "britain": "GBR", "great britain": "GBR", "england": "GBR",
    "united kingdom": "GBR",
    "russia": "RUS", "china": "CHN", "south korea": "KOR", "korea": "KOR", "north korea": "PRK",
    "iran": "IRN", "uae": "ARE", "emirates": "ARE", "saudi": "SAU", "saudi arabia": "SAU",
    "drc": "COD", "dr congo": "COD", "congo": "COG", "ivory coast": "CIV", "czechia": "CZE",
    "czech republic": "CZE", "turkey": "TUR", "turkiye": "TUR", "türkiye": "TUR",
    "vietnam": "VNM", "laos": "LAO", "syria": "SYR", "bolivia": "BOL", "venezuela": "VEN",
    "tanzania": "TZA", "taiwan": "TWN", "palestine": "PSE", "macedonia": "MKD",
    "bosnia": "BIH", "moldova": "MDA", "eswatini": "SWZ", "swaziland": "SWZ",
    "france": "FRA", "norway": "NOR", "kosovo": "XKX", "somaliland": "SOL",
}

# Handy named points (lon, lat) for routes and markers.
PLACES = {
    "strait of hormuz": (56.4, 26.6), "hormuz": (56.4, 26.6),
    "bab-el-mandeb": (43.4, 12.6), "bab el mandeb": (43.4, 12.6),
    "suez canal": (32.35, 30.6), "suez": (32.35, 30.6),
    "panama canal": (-79.7, 9.1), "panama canal ": (-79.7, 9.1),
    "strait of malacca": (100.5, 3.2), "malacca": (100.5, 3.2),
    "bosporus": (29.05, 41.1), "turkish straits": (29.05, 41.1),
    "strait of gibraltar": (-5.6, 35.95), "gibraltar": (-5.6, 35.95),
    "taiwan strait": (119.5, 24.3), "english channel": (-1.0, 50.2),
    "cape of good hope": (18.47, -34.36), "red sea": (38.5, 20.0),
    "persian gulf": (51.5, 27.0), "black sea": (34.0, 43.3), "south china sea": (114.0, 13.0),
    "mediterranean": (18.0, 35.0), "baltic sea": (19.0, 57.0), "north sea": (3.0, 56.0),
    "arabian sea": (65.0, 15.0), "gulf of aden": (48.0, 12.5), "horn of africa": (51.0, 10.5),
    "indian ocean": (78.0, -10.0), "atlantic": (-35.0, 25.0), "pacific": (-150.0, 10.0),
    "new york": (-74.0, 40.7), "washington": (-77.04, 38.9), "london": (-0.13, 51.5),
    "paris": (2.35, 48.86), "berlin": (13.4, 52.52), "moscow": (37.6, 55.75),
    "beijing": (116.4, 39.9), "shanghai": (121.47, 31.23), "tokyo": (139.7, 35.68),
    "delhi": (77.2, 28.6), "mumbai": (72.88, 19.08), "dubai": (55.27, 25.2),
    "riyadh": (46.7, 24.7), "tehran": (51.39, 35.69), "istanbul": (28.98, 41.01),
    "lagos": (3.38, 6.52), "abuja": (7.49, 9.06), "nairobi": (36.82, -1.29),
    "cairo": (31.24, 30.04), "johannesburg": (28.05, -26.2), "jakarta": (106.85, -6.2),
    "singapore": (103.82, 1.35), "sydney": (151.2, -33.87), "sao paulo": (-46.63, -23.55),
    "brasilia": (-47.88, -15.79), "buenos aires": (-58.38, -34.6), "mexico city": (-99.13, 19.43),
    "kyiv": (30.52, 50.45), "kiev": (30.52, 50.45), "rotterdam": (4.48, 51.92),
    "hong kong": (114.17, 22.32), "seoul": (126.98, 37.57), "taipei": (121.56, 25.03),
    "frankfurt": (8.68, 50.11), "brussels": (4.35, 50.85), "rome": (12.5, 41.9),
    "madrid": (-3.7, 40.42), "ankara": (32.85, 39.93), "karachi": (67.0, 24.86),
    "dhaka": (90.41, 23.81), "manila": (120.98, 14.6), "bangkok": (100.5, 13.75),
    "kuala lumpur": (101.69, 3.14), "hanoi": (105.85, 21.03), "lima": (-77.04, -12.05),
    "bogota": (-74.07, 4.71), "santiago": (-70.65, -33.45), "caracas": (-66.9, 10.5),
    "havana": (-82.37, 23.11), "accra": (-0.19, 5.6), "addis ababa": (38.75, 9.03),
    "kinshasa": (15.27, -4.44), "luanda": (13.23, -8.84), "dakar": (-17.45, 14.69),
}


@lru_cache(maxsize=1)
def countries():
    with open(os.path.join(ASSETS, "geo", "countries.geojson")) as fh:
        feats = json.load(fh)["features"]
    index = {}
    for f in feats:
        p = f["properties"]
        code = p.get("ADM0_A3") or p.get("ISO_A3")
        p["CODE"] = code
        for k in ("NAME", "NAME_LONG", "ADMIN", "NAME_EN", "FORMAL_EN", "ISO_A3", "ADM0_A3"):
            v = p.get(k)
            if v and v != "-99":
                index.setdefault(str(v).lower(), f)
    for alias, code in ALIASES.items():
        if code.lower() in index:
            index.setdefault(alias, index[code.lower()])
    return feats, index


def find_country(name):
    feats, index = countries()
    key = str(name).strip().lower()
    if key in index:
        return index[key]
    if key in ALIASES and ALIASES[key].lower() in index:
        return index[ALIASES[key].lower()]
    for k, f in index.items():
        if key and (k.startswith(key) or key in k.split()):
            return f
    return None


def resolve_point(p):
    """Accepts [lon, lat], {"lon":..,"lat":..}, a place name or a country name."""
    if isinstance(p, (list, tuple)) and len(p) == 2:
        return float(p[0]), float(p[1])
    if isinstance(p, dict):
        return float(p["lon"]), float(p["lat"])
    key = str(p).strip().lower()
    if key in PLACES:
        return PLACES[key]
    f = find_country(key)
    if f:
        pr = f["properties"]
        return float(pr["LABEL_X"]), float(pr["LABEL_Y"])
    raise ValueError(f"Unknown place or country: {p!r} - give [lon, lat] instead")


def rings(feature):
    g = feature["geometry"]
    if g["type"] == "Polygon":
        return [g["coordinates"][0]]
    if g["type"] == "MultiPolygon":
        return [poly[0] for poly in g["coordinates"]]
    return []


def main_bbox(feature):
    """Bounding box of the country's largest landmass (ignores far islands/territories)."""
    best, area = None, -1
    for r in rings(feature):
        xs = [c[0] for c in r]
        ys = [c[1] for c in r]
        a = (max(xs) - min(xs)) * (max(ys) - min(ys))
        if a > area:
            best, area = (min(xs), min(ys), max(xs), max(ys)), a
    return best


# ---------------------------------------------------------------- projection
def proj(lon, lat):
    lat = max(-85.0, min(85.0, lat))
    phi = math.radians(lat)
    return math.radians(lon), 1.25 * math.log(math.tan(math.pi / 4 + 0.4 * phi))
