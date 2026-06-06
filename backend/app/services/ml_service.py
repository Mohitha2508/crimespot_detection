import json
from datetime import datetime
from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier

from app.config import settings
from app.schemas import ModelMetrics, RiskPrediction

MODEL_DIR = Path(__file__).resolve().parent.parent.parent / "models"
METRICS_PATH = MODEL_DIR / "metrics.json"


def _risk_level(score: float) -> str:
    if score >= 0.7:
        return "High"
    if score >= 0.4:
        return "Medium"
    return "Low"


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["hour"] = pd.to_datetime(df["reported_at"]).dt.hour
    df["day_of_week"] = pd.to_datetime(df["reported_at"]).dt.dayofweek
    df["month"] = pd.to_datetime(df["reported_at"]).dt.month
    df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)

    area_counts = df.groupby("area").size().rename("area_crime_count")
    df = df.merge(area_counts, on="area", how="left")

    lat_bins = pd.cut(df["latitude"], bins=10, labels=False)
    lon_bins = pd.cut(df["longitude"], bins=10, labels=False)
    df["grid_cell"] = lat_bins.astype(str) + "_" + lon_bins.astype(str)
    grid_counts = df.groupby("grid_cell").size().rename("grid_crime_count")
    df = df.merge(grid_counts, on="grid_cell", how="left")

    return df


def train_hotspot_model(records: list[dict]) -> ModelMetrics:
    if len(records) < 50:
        raise ValueError("At least 50 crime records required for training")

    df = pd.DataFrame(records)
    df = build_features(df)

    threshold = df["area_crime_count"].quantile(0.75)
    df["is_hotspot"] = (df["area_crime_count"] >= threshold).astype(int)

    feature_cols = [
        "latitude", "longitude", "hour", "day_of_week",
        "month", "is_weekend", "area_crime_count", "grid_crime_count", "severity",
    ]
    X = df[feature_cols].fillna(0)
    y = df["is_hotspot"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = XGBClassifier(
        n_estimators=100,
        max_depth=5,
        learning_rate=0.1,
        random_state=42,
        eval_metric="logloss",
    )
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    metrics = ModelMetrics(
        accuracy=round(float(accuracy_score(y_test, y_pred)), 4),
        precision=round(float(precision_score(y_test, y_pred, zero_division=0)), 4),
        recall=round(float(recall_score(y_test, y_pred, zero_division=0)), 4),
        f1_score=round(float(f1_score(y_test, y_pred, zero_division=0)), 4),
        trained_at=datetime.utcnow().isoformat(),
    )

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    model_path = MODEL_DIR / "hotspot_model.joblib"
    joblib.dump({"model": model, "feature_cols": feature_cols}, model_path)
    METRICS_PATH.write_text(metrics.model_dump_json())

    return metrics


def load_model():
    path = Path(settings.ml_model_path)
    if not path.is_absolute():
        path = Path(__file__).resolve().parent.parent.parent / path
    if not path.exists():
        return None
    return joblib.load(path)


def get_model_metrics() -> ModelMetrics | None:
    if not METRICS_PATH.exists():
        return None
    data = json.loads(METRICS_PATH.read_text())
    return ModelMetrics(**data)


def predict_hotspots(records: list[dict]) -> list[RiskPrediction]:
    bundle = load_model()
    if not bundle or not records:
        return _fallback_predictions(records)

    df = pd.DataFrame(records)
    df = build_features(df)
    feature_cols = bundle["feature_cols"]
    model = bundle["model"]

    areas = df.groupby("area").agg(
        latitude=("latitude", "mean"),
        longitude=("longitude", "mean"),
        area_crime_count=("area_crime_count", "first"),
        grid_crime_count=("grid_crime_count", "first"),
        severity=("severity", "mean"),
        category=("category", lambda x: x.mode().iloc[0] if len(x) else "Unknown"),
    ).reset_index()

    now = datetime.utcnow()
    areas["hour"] = now.hour
    areas["day_of_week"] = now.weekday()
    areas["month"] = now.month
    areas["is_weekend"] = 1 if now.weekday() >= 5 else 0

    X = areas[feature_cols].fillna(0)
    proba = model.predict_proba(X)[:, 1]

    predictions = []
    for idx, row in areas.iterrows():
        score = float(proba[idx])
        predictions.append(
            RiskPrediction(
                latitude=round(float(row["latitude"]), 6),
                longitude=round(float(row["longitude"]), 6),
                area=row["area"],
                risk_score=round(score, 4),
                risk_level=_risk_level(score),
                predicted_category=row["category"],
            )
        )

    return sorted(predictions, key=lambda p: p.risk_score, reverse=True)


def _fallback_predictions(records: list[dict]) -> list[RiskPrediction]:
    if not records:
        return []

    df = pd.DataFrame(records)
    grouped = df.groupby("area").agg(
        latitude=("latitude", "mean"),
        longitude=("longitude", "mean"),
        count=("id", "count"),
        category=("category", lambda x: x.mode().iloc[0]),
    ).reset_index()

    max_count = grouped["count"].max() or 1
    predictions = []
    for _, row in grouped.iterrows():
        score = row["count"] / max_count
        predictions.append(
            RiskPrediction(
                latitude=round(float(row["latitude"]), 6),
                longitude=round(float(row["longitude"]), 6),
                area=row["area"],
                risk_score=round(score, 4),
                risk_level=_risk_level(score),
                predicted_category=row["category"],
            )
        )
    return sorted(predictions, key=lambda p: p.risk_score, reverse=True)
