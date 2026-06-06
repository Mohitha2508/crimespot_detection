import { useEffect, useState } from 'react';
import {
  getCrimes,
  createCrime,
  exportCrimes,
  getAvailableAreas,
  getAvailableCategories,
  updateCrime,
  deleteCrime,
} from '../services/api';

export default function Admin() {
  const [crimes, setCrimes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [exporting, setExporting] = useState(false);
  const [categories, setCategories] = useState([]);
  const [areas, setAreas] = useState([]);
  const [filters, setFilters] = useState({ category: '', area: '', status: '' });
  const [form, setForm] = useState({
    incident_id: '',
    category: 'Theft',
    description: '',
    latitude: '13.0827',
    longitude: '80.2707',
    area: 'Downtown',
    reported_at: new Date().toISOString().slice(0, 16),
    severity: 2,
    status: 'reported',
  });
  const [message, setMessage] = useState(null);

  const getQueryParams = (override = {}) => {
    return Object.fromEntries(
      Object.entries({ ...filters, ...override, limit: 50 }).filter(
        ([_, value]) => value !== '' && value != null
      )
    );
  };

  const loadCrimes = (override = {}) => {
    setLoading(true);
    getCrimes(getQueryParams(override))
      .then((res) => setCrimes(res.data))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    getAvailableCategories().then((res) => {
      setCategories(res.data.map((item) => item.category ?? item));
    }).catch(() => setCategories([]));
    getAvailableAreas().then((res) => setAreas(res.data)).catch(() => setAreas([]));
  }, []);

  useEffect(() => { loadCrimes(); }, [filters]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setMessage(null);
    try {
      await createCrime({
        ...form,
        latitude: parseFloat(form.latitude),
        longitude: parseFloat(form.longitude),
        severity: parseInt(form.severity, 10),
        reported_at: new Date(form.reported_at).toISOString(),
      });
      setMessage('Crime report added successfully!');
      setForm({ ...form, incident_id: '', description: '' });
      loadCrimes();
    } catch (err) {
      setMessage(err.response?.data?.detail || 'Failed to add report');
    }
  };

  const handleExport = async () => {
    setExporting(true);
    setMessage(null);
    try {
      const res = await exportCrimes(getQueryParams());
      const filename = res.headers['content-disposition']?.split('filename=')[1] || 'crimes.csv';
      const blob = new Blob([res.data], { type: 'text/csv;charset=utf-8;' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = filename.replace(/"/g, '');
      a.click();
      URL.revokeObjectURL(url);
      setMessage('Export completed successfully.');
    } catch {
      setMessage('Export failed.');
    } finally {
      setExporting(false);
    }
  };

  const handleStatusUpdate = async (incidentId, status) => {
    setMessage(null);
    try {
      const res = await updateCrime(incidentId, { status });
      setCrimes((prev) => prev.map((item) => (item.incident_id === incidentId ? res.data : item)));
      setMessage(`Status updated to ${status}.`);
    } catch (err) {
      setMessage(err.response?.data?.detail || 'Failed to update status');
    }
  };

  const handleDelete = async (incidentId) => {
    if (!window.confirm('Delete this report permanently?')) {
      return;
    }
    setMessage(null);
    try {
      await deleteCrime(incidentId);
      setCrimes((prev) => prev.filter((item) => item.incident_id !== incidentId));
      setMessage('Crime report deleted successfully.');
    } catch (err) {
      setMessage(err.response?.data?.detail || 'Failed to delete report');
    }
  };

  const resetFilters = () => setFilters({ category: '', area: '', status: '' });

  return (
    <>
      <div className="page-header">
        <h2>Administrative Dashboard</h2>
        <p>Manage crime reports, monitor hotspots, and export filtered data</p>
      </div>

      <div className="card">
        <h3>Report Filters</h3>
        <div className="filters">
          <select value={filters.category} onChange={(e) => setFilters({ ...filters, category: e.target.value })}>
            <option value="">All Categories</option>
            {categories.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
          <select value={filters.area} onChange={(e) => setFilters({ ...filters, area: e.target.value })}>
            <option value="">All Areas</option>
            {areas.map((a) => (
              <option key={a} value={a}>{a}</option>
            ))}
          </select>
          <select value={filters.status} onChange={(e) => setFilters({ ...filters, status: e.target.value })}>
            <option value="">All Statuses</option>
            <option value="reported">Reported</option>
            <option value="investigating">Investigating</option>
            <option value="resolved">Resolved</option>
          </select>
          <button className="secondary" type="button" onClick={resetFilters}>Reset Filters</button>
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <h3>Report New Incident</h3>
          <form onSubmit={handleSubmit} className="form-grid">
            <input placeholder="Incident ID" value={form.incident_id} onChange={(e) => setForm({ ...form, incident_id: e.target.value })} required />
            <select value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}>
              {['Theft', 'Assault', 'Burglary', 'Vandalism', 'Robbery', 'Fraud', 'Drug Offense', 'Vehicle Theft'].map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
            <input placeholder="Area" value={form.area} onChange={(e) => setForm({ ...form, area: e.target.value })} required />
            <input placeholder="Latitude" value={form.latitude} onChange={(e) => setForm({ ...form, latitude: e.target.value })} required />
            <input placeholder="Longitude" value={form.longitude} onChange={(e) => setForm({ ...form, longitude: e.target.value })} required />
            <select value={form.status} onChange={(e) => setForm({ ...form, status: e.target.value })}>
              <option value="reported">Reported</option>
              <option value="investigating">Investigating</option>
              <option value="resolved">Resolved</option>
            </select>
            <input type="datetime-local" value={form.reported_at} onChange={(e) => setForm({ ...form, reported_at: e.target.value })} required />
            <input type="number" min="1" max="5" placeholder="Severity" value={form.severity} onChange={(e) => setForm({ ...form, severity: e.target.value })} />
            <textarea placeholder="Description" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} rows={3} />
            <button type="submit">Submit Report</button>
          </form>
          {message && <div className={message.toLowerCase().includes('failed') ? 'alert alert-error' : 'alert alert-success'}>{message}</div>}
        </div>

        <div className="card">
          <h3>Quick Actions</h3>
          <div className="card-actions">
            <button onClick={handleExport} disabled={exporting}>{exporting ? 'Exporting...' : 'Export Filtered Data'}</button>
            <button className="secondary" onClick={() => loadCrimes()}>Refresh Reports</button>
          </div>
          <div className="stat-card" style={{ marginTop: '1.5rem' }}>
            <div className="label">Active Reports</div>
            <div className="value accent">{crimes.length}</div>
          </div>
        </div>
      </div>

      <div className="card">
        <h3>Recent Crime Reports</h3>
        {loading ? (
          <div className="loading">Loading...</div>
        ) : (
          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>Incident ID</th>
                  <th>Category</th>
                  <th>Area</th>
                  <th>Date</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {crimes.map((c) => (
                  <tr key={c.id}>
                    <td>{c.incident_id}</td>
                    <td>{c.category}</td>
                    <td>{c.area}</td>
                    <td>{new Date(c.reported_at).toLocaleString()}</td>
                    <td><span className={`status-pill ${c.status}`}>{c.status}</span></td>
                    <td>
                      <button type="button" onClick={() => handleStatusUpdate(c.incident_id, 'resolved')}>Resolve</button>
                      <button type="button" className="secondary" onClick={() => handleDelete(c.incident_id)}>Delete</button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </>
  );
}
