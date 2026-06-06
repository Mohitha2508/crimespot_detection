"""Prefill geocode cache by reverse-geocoding unique coordinates from the DB.

Run with PYTHONPATH pointing at backend folder, for example:

Windows PowerShell:
$env:PYTHONPATH='D:/Smart_traffic_management/backend'; python scripts/prefill_geocode_cache.py

"""
from collections import defaultdict
from time import sleep

from app.database import SessionLocal
from app.services.geocode import reverse_geocode, _load_cache, _save_cache
from app.database import CrimeRecord, HotspotPrediction


def gather_unique_coords(db):
    coords = defaultdict(list)
    # use both crime records and stored predictions
    for r in db.query(CrimeRecord).all():
        coords[(round(r.latitude, 5), round(r.longitude, 5))].append((r.incident_id, r.area))

    for p in db.query(HotspotPrediction).all():
        coords[(round(p.latitude, 5), round(p.longitude, 5))].append((f'pred-{p.id}', p.area))

    return coords


def main():
    db = SessionLocal()
    cache = _load_cache()
    coords = gather_unique_coords(db)
    total = len(coords)
    print(f'Found {total} unique coordinate keys to resolve')
    i = 0
    for (lat, lon), examples in coords.items():
        i += 1
        key = f"{lat}:{lon}"
        if key in cache:
            print(f'[{i}/{total}] cached: {key} -> {cache[key]}')
            continue
        print(f'[{i}/{total}] resolving: {key} (example area: {examples[0][1]})')
        name = reverse_geocode(lat, lon)
        if name:
            cache[key] = name
            _save_cache(cache)
            print(f'  -> {name}')
        else:
            print('  -> no result')
        # be polite to Nominatim
        sleep(1)

    print('Prefill complete.')


if __name__ == '__main__':
    main()
