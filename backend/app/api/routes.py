import csv
import io
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database import CrimeRecord, get_db
from app.schemas import (
    AreaStat,
    CategoryStat,
    CrimeRecordCreate,
    CrimeRecordResponse,
    CrimeRecordUpdate,
    DashboardSummary,
    HeatmapPoint,
    ModelMetrics,
    RiskPrediction,
    TemporalPattern,
    TrendPoint,
)
from app.services.analytics import (
    get_area_comparison,
    get_category_distribution,
    get_crime_records,
    get_dashboard_summary,
    get_heatmap_data,
    get_monthly_trends,
    get_stored_predictions,
    get_temporal_patterns,
    get_unique_areas,
    get_unique_categories,
    get_yearly_trends,
    save_predictions,
)
from app.services.geocode import reverse_geocode
from app.services.ml_service import get_model_metrics, load_model, predict_hotspots, train_hotspot_model

router = APIRouter(prefix="/api")


def _record_to_dict(record: CrimeRecord) -> dict:
    return {
        "id": record.id,
        "incident_id": record.incident_id,
        "category": record.category,
        "latitude": record.latitude,
        "longitude": record.longitude,
        "area": record.area,
        "reported_at": record.reported_at.isoformat(),
        "severity": record.severity,
    }


@router.get("/health")
def health_check():
    return {"status": "ok", "service": "CrimeSpot API"}


@router.get("/crimes", response_model=list[CrimeRecordResponse])
def list_crimes(
    category: str | None = None,
    area: str | None = None,
    status: str | None = None,
    start_date: datetime | None = Query(default=None),
    end_date: datetime | None = Query(default=None),
    limit: int = Query(default=500, le=2000),
    db: Session = Depends(get_db),
):
    return get_crime_records(
        db,
        category=category,
        area=area,
        status=status,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
    )


@router.post("/crimes", response_model=CrimeRecordResponse, status_code=201)
def create_crime(payload: CrimeRecordCreate, db: Session = Depends(get_db)):
    existing = db.query(CrimeRecord).filter(CrimeRecord.incident_id == payload.incident_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Incident ID already exists")

    data = payload.model_dump()
    if data.get('area') and isinstance(data['area'], str):
        data['area'] = data['area'].strip()
    record = CrimeRecord(**data)
    db.add(record)
    db.commit()
    db.refresh(record)

    if load_model():
        records = db.query(CrimeRecord).all()
        predictions = predict_hotspots([_record_to_dict(r) for r in records])
        save_predictions(db, predictions)

    return record


@router.patch("/crimes/{incident_id}", response_model=CrimeRecordResponse)
def update_crime(incident_id: str, payload: CrimeRecordUpdate, db: Session = Depends(get_db)):
    record = db.query(CrimeRecord).filter(CrimeRecord.incident_id == incident_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Incident not found")

    update_data = payload.model_dump(exclude_none=True)
    # normalize area strings
    if 'area' in update_data and isinstance(update_data['area'], str):
        update_data['area'] = update_data['area'].strip()
    for field, value in update_data.items():
        setattr(record, field, value)

    db.commit()
    db.refresh(record)
    return record


@router.delete("/crimes/{incident_id}")
def delete_crime(incident_id: str, db: Session = Depends(get_db)):
    record = db.query(CrimeRecord).filter(CrimeRecord.incident_id == incident_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Incident not found")
    db.delete(record)
    db.commit()
    return {"detail": "Crime report deleted"}


@router.get("/categories", response_model=list[str])
def available_categories(db: Session = Depends(get_db)):
    return get_unique_categories(db)


@router.get("/areas", response_model=list[str])
def available_areas(db: Session = Depends(get_db)):
    return get_unique_areas(db)


@router.get("/heatmap", response_model=list[HeatmapPoint])
def heatmap(
    category: str | None = None,
    area: str | None = None,
    resolve: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    pts = get_heatmap_data(db, category=category, area=area)
    if not resolve:
        return pts

    resolved = []
    for p in pts:
        name = p.area
        if not name or name in ("", "Unknown"):
            try:
                g = reverse_geocode(p.latitude, p.longitude)
                if g:
                    name = g
            except Exception:
                pass
        resolved.append({
            "latitude": p.latitude,
            "longitude": p.longitude,
            "intensity": p.intensity,
            "category": p.category,
            "area": name,
        })
    return resolved


@router.get("/analytics/trends/monthly", response_model=list[TrendPoint])
def monthly_trends(months: int = Query(default=12, le=24), db: Session = Depends(get_db)):
    return get_monthly_trends(db, months=months)


@router.get("/analytics/trends/yearly", response_model=list[TrendPoint])
def yearly_trends(db: Session = Depends(get_db)):
    return get_yearly_trends(db)


@router.get("/analytics/categories", response_model=list[CategoryStat])
def category_stats(db: Session = Depends(get_db)):
    return get_category_distribution(db)


@router.get("/analytics/areas", response_model=list[AreaStat])
def area_stats(db: Session = Depends(get_db)):
    return get_area_comparison(db)


@router.get("/analytics/temporal/{pattern_type}", response_model=list[TemporalPattern])
def temporal_patterns(pattern_type: str, db: Session = Depends(get_db)):
    if pattern_type not in ("hour", "weekday", "month"):
        raise HTTPException(status_code=400, detail="pattern_type must be hour, weekday, or month")
    return get_temporal_patterns(db, pattern_type)


@router.get("/dashboard/summary", response_model=DashboardSummary)
def dashboard_summary(db: Session = Depends(get_db)):
    return get_dashboard_summary(db)


@router.get("/predictions", response_model=list[RiskPrediction])
def get_predictions(db: Session = Depends(get_db)):
    stored = get_stored_predictions(db)
    if stored:
        return stored

    records = db.query(CrimeRecord).all()
    predictions = predict_hotspots([_record_to_dict(r) for r in records])
    save_predictions(db, predictions)
    return predictions


@router.post("/predictions/train", response_model=ModelMetrics)
def train_model(db: Session = Depends(get_db)):
    records = db.query(CrimeRecord).all()
    if len(records) < 50:
        raise HTTPException(status_code=400, detail="Need at least 50 records to train")

    metrics = train_hotspot_model([_record_to_dict(r) for r in records])
    predictions = predict_hotspots([_record_to_dict(r) for r in records])
    save_predictions(db, predictions)
    return metrics


@router.get("/predictions/metrics", response_model=ModelMetrics | None)
def model_metrics():
    return get_model_metrics()


@router.get("/export/crimes")
def export_crimes(
    category: str | None = None,
    area: str | None = None,
    status: str | None = None,
    start_date: datetime | None = Query(default=None),
    end_date: datetime | None = Query(default=None),
    limit: int = Query(default=5000, le=10000),
    db: Session = Depends(get_db),
):
    records = get_crime_records(
        db,
        category=category,
        area=area,
        status=status,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
    )
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "incident_id", "category", "area", "latitude", "longitude",
        "reported_at", "severity", "status",
    ])
    for r in records:
        writer.writerow([
            r.incident_id, r.category, r.area, r.latitude, r.longitude,
            r.reported_at.isoformat(), r.severity, r.status,
        ])

    content = output.getvalue().encode('utf-8')
    response = StreamingResponse(
        iter([content]),
        media_type='text/csv',
        headers={
            'Content-Disposition': f'attachment; filename="crimespot_export_{datetime.utcnow().strftime("%Y%m%d")}.csv"',
        },
    )
    return response
