from datetime import datetime
from app.database import SessionLocal, CrimeRecord, init_db

# Sample rows provided by user
RAW = '''
51	Fraud	Downtown	6/6/2026	5
INC-2024-00270	Vandalism	Industrial Zone	6/6/2026	3
INC-2024-00231	Burglary	University District	6/2/2026	1
INC-2024-00354	Assault	Downtown	6/1/2026	1
INC-2024-00453	Drug Offense	Downtown	5/28/2026	3
INC-2024-00168	Drug Offense	Suburban West	5/28/2026	4
INC-2024-00288	Vandalism	Downtown	5/26/2026	3
INC-2024-00065	Drug Offense	Downtown	5/26/2026	1
INC-2024-00099	Vehicle Theft	Transit Hub	5/24/2026	1
INC-2024-00198	Vandalism	Downtown	5/20/2026	3
'''


def parse_line(line, idx):
    parts = [p.strip() for p in line.split('\t') if p.strip()]
    if not parts:
        return None
    if len(parts) == 5:
        incident_id, category, area, date_str, severity = parts
    else:
        # fallback: try whitespace split
        parts = line.split()
        if len(parts) >= 5:
            incident_id = parts[0]
            category = parts[1]
            area = parts[2]
            date_str = parts[3]
            severity = parts[4]
        else:
            return None

    if incident_id.isdigit():
        incident_id = f'AUTO-{int(datetime.utcnow().timestamp())}-{idx}'

    try:
        reported_at = datetime.strptime(date_str, '%m/%d/%Y')
    except Exception:
        try:
            reported_at = datetime.strptime(date_str, '%Y-%m-%d')
        except Exception:
            reported_at = datetime.utcnow()

    return {
        'incident_id': incident_id,
        'category': category,
        'area': area,
        'latitude': 13.0827,
        'longitude': 80.2707,
        'reported_at': reported_at,
        'severity': int(severity) if severity.isdigit() else 1,
        'description': '',
        'status': 'reported',
    }


def main():
    init_db()
    db = SessionLocal()
    inserted = 0
    for idx, line in enumerate(RAW.strip().splitlines(), start=1):
        item = parse_line(line, idx)
        if not item:
            continue
        exists = db.query(CrimeRecord).filter(CrimeRecord.incident_id == item['incident_id']).first()
        if exists:
            print(f"Skipping existing: {item['incident_id']}")
            continue
        rec = CrimeRecord(**item)
        db.add(rec)
        inserted += 1
    db.commit()
    print(f"Inserted {inserted} records")
    # Print stored area values for verification
    rows = db.query(CrimeRecord).order_by(CrimeRecord.reported_at.desc()).limit(20).all()
    for r in rows:
        print(r.incident_id, r.category, r.area, r.reported_at.date(), r.severity)


if __name__ == '__main__':
    main()
