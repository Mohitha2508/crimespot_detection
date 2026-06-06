import { useEffect, useState } from 'react';
import { MapContainer, TileLayer, CircleMarker, Popup } from 'react-leaflet';
import { getPredictions, trainModel, getModelMetrics } from '../services/api';

const riskClass = (level) => {
  if (level === 'High') return 'risk-high';
  if (level === 'Medium') return 'risk-medium';
  return 'risk-low';
};

const markerColor = (level) => {
  if (level === 'High') return '#dc2626';
  if (level === 'Medium') return '#d97706';
  return '#16a34a';
};

export default function Predictions() {
  const [predictions, setPredictions] = useState([]);
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [training, setTraining] = useState(false);
  const [message, setMessage] = useState(null);

  const riskSummary = predictions.reduce(
    (acc, item) => {
      acc.total += 1;
      if (item.risk_level === 'High') acc.high += 1;
      if (item.risk_level === 'Medium') acc.medium += 1;
      if (item.risk_level === 'Low') acc.low += 1;
      return acc;
    },
    { total: 0, high: 0, medium: 0, low: 0 }
  );

  const loadData = () => {
    setLoading(true);
    Promise.all([getPredictions(), getModelMetrics()])
      .then(([predRes, metricsRes]) => {
        setPredictions(predRes.data);
        setMetrics(metricsRes.data);
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => { loadData(); }, []);

  const handleTrain = async () => {
    setTraining(true);
    setMessage(null);
    try {
      const res = await trainModel();
      setMetrics(res.data);
      const predRes = await getPredictions();
      setPredictions(predRes.data);
      setMessage('Model trained successfully!');
    } catch (err) {
      setMessage(err.response?.data?.detail || 'Training failed. Ensure at least 50 records exist.');
    } finally {
      setTraining(false);
    }
  };

  const center = predictions.length
    ? [predictions[0].latitude, predictions[0].longitude]
    : [13.0827, 80.2707];

  return (
    <>
      <div className="page-header">
        <h2>Hotspot Prediction</h2>
        <p>ML-powered crime risk scores using XGBoost classification</p>
      </div>

      <div className="filters">
        <button onClick={handleTrain} disabled={training}>
          {training ? 'Training...' : 'Train XGBoost Model'}
        </button>
        <button className="secondary" onClick={loadData}>Refresh Predictions</button>
      </div>

      {message && (
        <div className={message.toLowerCase().includes('failed') ? 'alert alert-error' : 'alert alert-success'}>
          {message}
        </div>
      )}

      <div className="grid-2">
        <div className="stat-card">
          <div className="label">Predicted Areas</div>
          <div className="value accent">{riskSummary.total}</div>
        </div>
        <div className="stat-card">
          <div className="label">High Risk Zones</div>
          <div className="value danger">{riskSummary.high}</div>
        </div>
        <div className="stat-card">
          <div className="label">Medium Risk Zones</div>
          <div className="value warning">{riskSummary.medium}</div>
        </div>
        <div className="stat-card">
          <div className="label">Low Risk Zones</div>
          <div className="value success">{riskSummary.low}</div>
        </div>
      </div>

      {metrics && (
        <div className="card">
          <h3>Model Evaluation Metrics</h3>
          <div className="metrics-grid">
            <div className="metric-item">
              <div className="metric-value">{(metrics.accuracy * 100).toFixed(1)}%</div>
              <div className="metric-label">Accuracy</div>
            </div>
            <div className="metric-item">
              <div className="metric-value">{(metrics.precision * 100).toFixed(1)}%</div>
              <div className="metric-label">Precision</div>
            </div>
            <div className="metric-item">
              <div className="metric-value">{(metrics.recall * 100).toFixed(1)}%</div>
              <div className="metric-label">Recall</div>
            </div>
            <div className="metric-item">
              <div className="metric-value">{(metrics.f1_score * 100).toFixed(1)}%</div>
              <div className="metric-label">F1-Score</div>
            </div>
          </div>
        </div>
      )}

      {loading ? (
        <div className="loading">Loading predictions...</div>
      ) : (
        <>
          <div className="map-container map-card">
            <MapContainer center={center} zoom={12} style={{ height: '100%', width: '100%' }}>
              <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
              {predictions.map((p, i) => (
                <CircleMarker
                  key={i}
                  center={[p.latitude, p.longitude]}
                  radius={10 + p.risk_score * 20}
                  pathOptions={{ color: markerColor(p.risk_level), fillColor: markerColor(p.risk_level), fillOpacity: 0.5 }}
                >
                  <Popup>
                    <strong>{p.area}</strong><br />
                    Risk: {p.risk_level} ({(p.risk_score * 100).toFixed(1)}%)<br />
                    Predicted: {p.predicted_category}
                  </Popup>
                </CircleMarker>
              ))}
            </MapContainer>
          </div>

          <div className="card">
            <h3>Risk Analysis by Area</h3>
            <div className="table-wrapper">
              <table>
                <thead>
                  <tr>
                    <th>Area</th>
                    <th>Risk Score</th>
                    <th>Risk Level</th>
                    <th>Predicted Category</th>
                  </tr>
                </thead>
                <tbody>
                  {predictions.map((p, i) => (
                    <tr key={i}>
                      <td>{p.area}</td>
                      <td>{(p.risk_score * 100).toFixed(1)}%</td>
                      <td><span className={`risk-badge ${riskClass(p.risk_level)}`}>{p.risk_level}</span></td>
                      <td>{p.predicted_category}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </>
  );
}
