from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class CrimeRecordBase(BaseModel):
    incident_id: str
    category: str
    description: Optional[str] = None
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    area: str
    city: str = "Metro City"
    reported_at: datetime
    severity: int = Field(default=1, ge=1, le=5)
    status: str = "reported"


class CrimeRecordCreate(CrimeRecordBase):
    pass


class CrimeRecordUpdate(BaseModel):
    status: str | None = None
    category: str | None = None
    description: Optional[str] = None
    area: Optional[str] = None
    severity: Optional[int] = Field(None, ge=1, le=5)
    reported_at: Optional[datetime] = None


class CrimeRecordResponse(CrimeRecordBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class HeatmapPoint(BaseModel):
    latitude: float
    longitude: float
    intensity: float
    category: str
    area: str


class TrendPoint(BaseModel):
    period: str
    count: int


class CategoryStat(BaseModel):
    category: str
    count: int
    percentage: float


class AreaStat(BaseModel):
    area: str
    count: int
    avg_severity: float


class TemporalPattern(BaseModel):
    label: str
    count: int


class RiskPrediction(BaseModel):
    latitude: float
    longitude: float
    area: str
    risk_score: float
    risk_level: str
    predicted_category: Optional[str] = None


class DashboardSummary(BaseModel):
    total_crimes: int
    high_risk_areas: int
    avg_monthly_crimes: float
    top_category: str
    recent_alerts: list[str]


class ModelMetrics(BaseModel):
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    trained_at: Optional[str] = None
