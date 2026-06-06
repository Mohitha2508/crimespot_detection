"""Generate and seed sample crime records for CrimeSpot."""

import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.database import CrimeRecord, SessionLocal, init_db

CATEGORIES = [
    "Theft", "Assault", "Burglary", "Vandalism",
    "Robbery", "Fraud", "Drug Offense", "Vehicle Theft",
]

AREAS = [
    {"name": "Downtown", "lat": 13.0827, "lon": 80.2707},
    {"name": "Central Market", "lat": 13.0604, "lon": 80.2496},
    {"name": "Industrial Zone", "lat": 13.1143, "lon": 80.1548},
    {"name": "Residential North", "lat": 13.1300, "lon": 80.2100},
    {"name": "Residential South", "lat": 13.0400, "lon": 80.2300},
    {"name": "University District", "lat": 13.0108, "lon": 80.2354},
    {"name": "Waterfront", "lat": 13.0500, "lon": 80.2800},
    {"name": "Suburban East", "lat": 13.0700, "lon": 80.3000},
    {"name": "Suburban West", "lat": 13.0900, "lon": 80.2000},
    {"name": "Transit Hub", "lat": 13.0820, "lon": 80.2750},
]

HIGH_CRIME_AREAS = {"Downtown", "Central Market", "Transit Hub", "Industrial Zone"}


def generate_records(count: int = 500) -> list[CrimeRecord]:
    records = []
    start_date = datetime.utcnow() - timedelta(days=730)

    for i in range(count):
        if random.random() < 0.55:
            area_info = next(a for a in AREAS if a["name"] in HIGH_CRIME_AREAS)
        else:
            area_info = random.choice(AREAS)

        days_offset = random.randint(0, 730)
        hour = random.choices(
            range(24),
            weights=[1, 1, 1, 1, 2, 3, 4, 5, 5, 4, 4, 5, 6, 5, 4, 5, 6, 8, 9, 8, 6, 4, 3, 2],
        )[0]

        reported_at = start_date + timedelta(days=days_offset, hours=hour, minutes=random.randint(0, 59))
        category = random.choice(CATEGORIES)
        severity = random.choices([1, 2, 3, 4, 5], weights=[10, 25, 35, 20, 10])[0]

        records.append(
            CrimeRecord(
                incident_id=f"INC-{2024}-{i + 1:05d}",
                category=category,
                description=f"{category} incident reported in {area_info['name']}",
                latitude=round(area_info["lat"] + random.uniform(-0.008, 0.008), 6),
                longitude=round(area_info["lon"] + random.uniform(-0.008, 0.008), 6),
                area=area_info["name"],
                city="Metro City",
                reported_at=reported_at,
                severity=severity,
                status=random.choice(["reported", "investigating", "closed"]),
            )
        )

    return records


def seed(count: int = 500):
    init_db()
    db = SessionLocal()
    try:
        existing = db.query(CrimeRecord).count()
        if existing > 0:
            print(f"Database already has {existing} records. Skipping seed.")
            return

        records = generate_records(count)
        db.add_all(records)
        db.commit()
        print(f"Seeded {count} crime records successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_count = int(sys.argv[1]) if len(sys.argv) > 1 else 500
    seed(seed_count)
