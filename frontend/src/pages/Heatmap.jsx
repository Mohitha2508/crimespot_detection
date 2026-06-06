import { useEffect, useState } from 'react';
import { MapContainer, TileLayer, CircleMarker, Popup } from 'react-leaflet';
import { getHeatmap, getCrimes, getAvailableCategories, getAvailableAreas } from '../services/api';

export default function Heatmap() {
  const [points, setPoints] = useState([]);
  const [crimes, setCrimes] = useState([]);
  const [categories, setCategories] = useState([]);
  const [areas, setAreas] = useState([]);
  const [category, setCategory] = useState('');
  const [area, setArea] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getAvailableCategories().then((res) => setCategories(res.data)).catch(() => setCategories([]));
    getAvailableAreas().then((res) => setAreas(res.data)).catch(() => setAreas([]));
  }, []);

  useEffect(() => {
    setLoading(true);
    const params = {
      ...(category ? { category } : {}),
      ...(area ? { area } : {}),
      resolve: true,
    };
    Promise.all([getHeatmap(params), getCrimes({ ...params, limit: 200 })])
      .then(([heatRes, crimeRes]) => {
        setPoints(heatRes.data);
        setCrimes(crimeRes.data);
      })
      .finally(() => setLoading(false));
  }, [category, area]);

  const center = points.length
    ? [points.reduce((s, p) => s + p.latitude, 0) / points.length,
       points.reduce((s, p) => s + p.longitude, 0) / points.length]
    : [13.0827, 80.2707];

  const getColor = (intensity) => {
    if (intensity > 0.7) return '#dc2626';
    if (intensity > 0.4) return '#f59e0b';
    return '#22c55e';
  };

  return (
    <>
      <div className="page-header">
        <h2>Crime Heatmap Visualization</h2>
        <p>Geospatial crime density map with interactive filters</p>
      </div>

      <div className="filters">
        <select value={category} onChange={(e) => setCategory(e.target.value)}>
          <option value="">All Categories</option>
          {categories.map((c) => (
            <option key={c} value={c}>{c}</option>
          ))}
        </select>
        <select value={area} onChange={(e) => setArea(e.target.value)}>
          <option value="">All Areas</option>
          {areas.map((a) => (
            <option key={a} value={a}>{a}</option>
          ))}
        </select>
      </div>

      {loading ? (
        <div className="loading">Loading map data...</div>
      ) : (
        <>
          <div className="map-container">
            <MapContainer center={center} zoom={13} style={{ height: '100%', width: '100%' }}>
              <TileLayer
                attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
                url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
              />
              {points.map((p, i) => (
                <CircleMarker
                  key={i}
                  center={[p.latitude, p.longitude]}
                  radius={8 + p.intensity * 15}
                  pathOptions={{ color: getColor(p.intensity), fillColor: getColor(p.intensity), fillOpacity: 0.6 }}
                >
                  <Popup>
                      <strong>{p.area || `${p.latitude.toFixed(5)}, ${p.longitude.toFixed(5)}`}</strong><br />
                      Category: {p.category}<br />
                      Coordinates: {p.latitude.toFixed(5)}, {p.longitude.toFixed(5)}<br />
                      Intensity: {(p.intensity * 100).toFixed(0)}%
                  </Popup>
                </CircleMarker>
              ))}
            </MapContainer>
          </div>
          <div className="legend-row">
            <div className="legend-item">
              <span className="legend-chip high" /> High intensity
            </div>
            <div className="legend-item">
              <span className="legend-chip medium" /> Medium intensity
            </div>
            <div className="legend-item">
              <span className="legend-chip low" /> Low intensity
            </div>
          </div>
        </>
      )}

      <div className="card" style={{ marginTop: '1.5rem' }}>
        <h3>Recent Incidents ({crimes.length})</h3>
        <div className="table-wrapper">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Category</th>
                <th>Area</th>
                <th>Date</th>
                <th>Severity</th>
              </tr>
            </thead>
            <tbody>
              {crimes.slice(0, 10).map((c) => (
                <tr key={c.id}>
                  <td>{c.incident_id}</td>
                  <td>{c.category}</td>
                  <td>{c.area}</td>
                  <td>{new Date(c.reported_at).toLocaleDateString()}</td>
                  <td>{c.severity}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </>
  );
}
