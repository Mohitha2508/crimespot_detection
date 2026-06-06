from datetime import datetime, timedelta
from collections import Counter

import numpy as np
import pandas as pd
from sqlalchemy.orm import Session
from sqlalchemy import func, extract

from app.database import CrimeRecord, HotspotPrediction
from app.schemas import (
    AreaStat,
    CategoryStat,
    DashboardSummary,
    HeatmapPoint,
    RiskPrediction,
    TemporalPattern,
    TrendPoint,
)


def get_crime_records(
    db: Session,
    category: str | None = None,
    area: str | None = None,
    status: str | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    limit: int = 500,
):
    query = db.query(CrimeRecord)
    if category:
        query = query.filter(CrimeRecord.category == category)
    if area:
        query = query.filter(CrimeRecord.area == area)
    if status:
        query = query.filter(CrimeRecord.status == status)
    if start_date:
        query = query.filter(CrimeRecord.reported_at >= start_date)
    if end_date:
        query = query.filter(CrimeRecord.reported_at <= end_date)
    return query.order_by(CrimeRecord.reported_at.desc()).limit(limit).all()


def get_heatmap_data(db: Session, category: str | None = None, area: str | None = None) -> list[HeatmapPoint]:
    records = get_crime_records(db, category=category, area=area, limit=2000)
    area_counts = Counter(r.area for r in records)
    max_count = max(area_counts.values()) if area_counts else 1

    points = []
    for record in records:
        intensity = area_counts[record.area] / max_count
        points.append(
            HeatmapPoint(
                latitude=record.latitude,
                longitude=record.longitude,
                intensity=round(intensity, 3),
                category=record.category,
                area=record.area,
            )
        )
    return points


def get_monthly_trends(db: Session, months: int = 12) -> list[TrendPoint]:
    cutoff = datetime.utcnow() - timedelta(days=months * 31)
    records = db.query(CrimeRecord).filter(CrimeRecord.reported_at >= cutoff).all()
    if not records:
        return []

    df = pd.DataFrame([{"month": r.reported_at.strftime("%Y-%m"), "id": r.id} for r in records])
    grouped = df.groupby("month").size().reset_index(name="count")
    return [TrendPoint(period=row["month"], count=int(row["count"])) for _, row in grouped.iterrows()]


def get_yearly_trends(db: Session) -> list[TrendPoint]:
    results = (
        db.query(extract("year", CrimeRecord.reported_at).label("year"), func.count(CrimeRecord.id))
        .group_by("year")
        .order_by("year")
        .all()
    )
    return [TrendPoint(period=str(int(year)), count=count) for year, count in results]


def get_category_distribution(db: Session) -> list[CategoryStat]:
    results = (
        db.query(CrimeRecord.category, func.count(CrimeRecord.id))
        .group_by(CrimeRecord.category)
        .order_by(func.count(CrimeRecord.id).desc())
        .all()
    )
    total = sum(count for _, count in results) or 1
    return [
        CategoryStat(category=cat, count=count, percentage=round(count / total * 100, 1))
        for cat, count in results
    ]


def get_unique_categories(db: Session) -> list[str]:
    results = db.query(CrimeRecord.category).distinct().order_by(CrimeRecord.category).all()
    return [row[0] for row in results]


def get_unique_areas(db: Session) -> list[str]:
    results = db.query(CrimeRecord.area).distinct().order_by(CrimeRecord.area).all()
    return [row[0] for row in results]


def get_area_comparison(db: Session) -> list[AreaStat]:
    results = (
        db.query(
            CrimeRecord.area,
            func.count(CrimeRecord.id),
            func.avg(CrimeRecord.severity),
        )
        .group_by(CrimeRecord.area)
        .order_by(func.count(CrimeRecord.id).desc())
        .all()
    )
    return [
        AreaStat(area=area, count=count, avg_severity=round(float(avg_sev or 0), 2))
        for area, count, avg_sev in results
    ]


def get_temporal_patterns(db: Session, pattern_type: str) -> list[TemporalPattern]:
    records = db.query(CrimeRecord).all()
    if not records:
        return []

    if pattern_type == "hour":
        labels = list(range(24))
        counts = Counter(r.reported_at.hour for r in records)
    elif pattern_type == "weekday":
        labels = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        counts = Counter(r.reported_at.weekday() for r in records)
        return [TemporalPattern(label=labels[i], count=counts.get(i, 0)) for i in range(7)]
    elif pattern_type == "month":
        labels = [
            "Jan", "Feb", "Mar", "Apr", "May", "Jun",
            "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
        ]
        counts = Counter(r.reported_at.month - 1 for r in records)
        return [TemporalPattern(label=labels[i], count=counts.get(i, 0)) for i in range(12)]
    else:
        return []

    return [TemporalPattern(label=str(h), count=counts.get(h, 0)) for h in labels]


def get_dashboard_summary(db: Session) -> DashboardSummary:
    total = db.query(func.count(CrimeRecord.id)).scalar() or 0
    categories = get_category_distribution(db)
    top_category = categories[0].category if categories else "N/A"

    high_risk = db.query(func.count(HotspotPrediction.id)).filter(
        HotspotPrediction.risk_level == "High"
    ).scalar() or 0

    monthly = get_monthly_trends(db, months=6)
    avg_monthly = round(sum(t.count for t in monthly) / max(len(monthly), 1), 1)

    recent_hotspots = (
        db.query(HotspotPrediction)
        .filter(HotspotPrediction.risk_level == "High")
        .order_by(HotspotPrediction.risk_score.desc())
        .limit(3)
        .all()
    )
    alerts = [f"High risk alert in {h.area} (score: {h.risk_score:.2f})" for h in recent_hotspots]

    return DashboardSummary(
        total_crimes=total,
        high_risk_areas=high_risk,
        avg_monthly_crimes=avg_monthly,
        top_category=top_category,
        recent_alerts=alerts,
    )


def save_predictions(db: Session, predictions: list[RiskPrediction], model_version: str = "v1"):
    db.query(HotspotPrediction).delete()
    for pred in predictions:
        db.add(
            HotspotPrediction(
                latitude=pred.latitude,
                longitude=pred.longitude,
                area=pred.area,
                risk_score=pred.risk_score,
                risk_level=pred.risk_level,
                predicted_category=pred.predicted_category,
                model_version=model_version,
            )
        )
    db.commit()


def get_stored_predictions(db: Session) -> list[RiskPrediction]:
    rows = db.query(HotspotPrediction).order_by(HotspotPrediction.risk_score.desc()).all()
    return [
        RiskPrediction(
            latitude=r.latitude,
            longitude=r.longitude,
            area=r.area,
            risk_score=r.risk_score,
            risk_level=r.risk_level,
            predicted_category=r.predicted_category,
        )
        for r in rows
    ]
