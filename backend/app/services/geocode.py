import json
from pathlib import Path
from typing import Optional

import requests

CACHE_PATH = Path(__file__).resolve().parent.parent.parent / '.cache'
CACHE_PATH.mkdir(parents=True, exist_ok=True)
CACHE_FILE = CACHE_PATH / 'geocode_cache.json'


def _load_cache() -> dict:
    if CACHE_FILE.exists():
        try:
            return json.loads(CACHE_FILE.read_text())
        except Exception:
            return {}
    return {}


def _save_cache(cache: dict):
    try:
        CACHE_FILE.write_text(json.dumps(cache))
    except Exception:
        pass


def _key(lat: float, lon: float) -> str:
    return f"{round(lat,5)}:{round(lon,5)}"


def reverse_geocode(lat: float, lon: float) -> Optional[str]:
    """Resolve coordinates to a human-friendly area name using Nominatim (OSM).

    Uses a simple JSON file cache to avoid repeated requests.
    Returns None if no name could be resolved or on failure.
    """
    cache = _load_cache()
    k = _key(lat, lon)
    if k in cache:
        return cache[k]

    url = "https://nominatim.openstreetmap.org/reverse"
    params = {
        "format": "jsonv2",
        "lat": lat,
        "lon": lon,
        "zoom": 8,
        "addressdetails": 1,
    }
    headers = {"User-Agent": "CrimeSpot/1.0 (contact: dev@example.com)"}
    try:
        resp = requests.get(url, params=params, headers=headers, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            addr = data.get("address", {})
            # Prefer common locality fields
            for key in ("city_district", "suburb", "neighbourhood", "town", "village", "county", "city"):
                if addr.get(key):
                    name = addr.get(key)
                    cache[k] = name
                    _save_cache(cache)
                    return name

            # fallback to display_name
            display = data.get("display_name")
            if display:
                cache[k] = display.split(",")[0]
                _save_cache(cache)
                return cache[k]
    except Exception:
        return None

    return None
