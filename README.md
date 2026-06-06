# CrimeSpot

AI-powered crime analysis and prediction platform for law enforcement agencies.

## Features

- **Crime Heatmap** — Geospatial visualization with category filters
- **Hotspot Prediction** — XGBoost-based risk scoring (Low / Medium / High)
- **Analytics Dashboard** — Trends, category distribution, temporal patterns
- **Risk Analysis** — Time-of-day, day-of-week, and seasonal patterns
- **Admin Panel** — Real-time reports, CSV export, incident management

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React, Vite, Leaflet, Chart.js |
| Backend | Python, FastAPI |
| ML | XGBoost, Scikit-learn, Pandas |
| Database | SQLite (dev) / PostgreSQL (prod) |

## Project Structure

```
Smart_traffic_management/
├── backend/           # FastAPI API + ML services
├── frontend/          # React dashboard
├── database/          # PostgreSQL schema
└── README.md
```

## Quick Start

### 1. Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
python scripts/seed_data.py  # Seed 500 sample records
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**

### 3. Train ML Model

1. Go to **Hotspot Prediction** page
2. Click **Train XGBoost Model**
3. View accuracy, precision, recall, F1-score

## PostgreSQL (Production)

```bash
psql -U postgres -f database/init.sql
```

Set in `backend/.env`:

```
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/crimespot
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/crimes` | List crime records |
| POST | `/api/crimes` | Add new incident |
| GET | `/api/heatmap` | Heatmap data points |
| GET | `/api/analytics/trends/monthly` | Monthly trends |
| GET | `/api/analytics/categories` | Category stats |
| GET | `/api/predictions` | Hotspot predictions |
| POST | `/api/predictions/train` | Train XGBoost model |
| GET | `/api/export/crimes` | Export CSV |

## ML Approach

1. **Preprocessing** — Feature engineering (hour, day, grid density)
2. **Classification** — XGBoost hotspot binary classifier
3. **Evaluation** — Accuracy, Precision, Recall, F1-Score
4. **Prediction** — Area-level risk scores with Low/Medium/High labels

## Future Enhancements

- Real-time crime data integration
- Deep learning forecasting
- Patrol route optimization
- Mobile app for field officers
- CCTV and emergency system integration
