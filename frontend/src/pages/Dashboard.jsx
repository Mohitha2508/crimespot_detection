import { useEffect, useState } from 'react';
import { Chart as ChartJS, CategoryScale, LinearScale, BarElement, LineElement, PointElement, Title, Tooltip, Legend, ArcElement } from 'chart.js';
import { Bar, Doughnut } from 'react-chartjs-2';
import { getDashboardSummary, getMonthlyTrends, getCategories } from '../services/api';

ChartJS.register(CategoryScale, LinearScale, BarElement, LineElement, PointElement, Title, Tooltip, Legend, ArcElement);

export default function Dashboard() {
  const [summary, setSummary] = useState(null);
  const [trends, setTrends] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    Promise.all([getDashboardSummary(), getMonthlyTrends(12), getCategories()])
      .then(([summaryRes, trendsRes, catRes]) => {
        setSummary(summaryRes.data);
        setTrends(trendsRes.data);
        setCategories(catRes.data);
      })
      .catch(() => setError('Failed to load dashboard data. Ensure the backend is running.'))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="loading">Loading dashboard...</div>;
  if (error) return <div className="error">{error}</div>;

  const trendChart = {
    labels: trends.map((t) => t.period),
    datasets: [{
      label: 'Crimes',
      data: trends.map((t) => t.count),
      backgroundColor: 'rgba(59, 130, 246, 0.6)',
      borderColor: '#3b82f6',
      borderWidth: 1,
    }],
  };

  const categoryChart = {
    labels: categories.slice(0, 6).map((c) => c.category),
    datasets: [{
      data: categories.slice(0, 6).map((c) => c.count),
      backgroundColor: ['#3b82f6', '#ef4444', '#f59e0b', '#22c55e', '#8b5cf6', '#06b6d4'],
    }],
  };

  return (
    <>
      <div className="page-header">
        <h2>Crime Analytics Dashboard</h2>
        <p>Overview of crime trends, statistics, and emerging hotspots</p>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="label">Total Crimes</div>
          <div className="value accent">{summary.total_crimes}</div>
        </div>
        <div className="stat-card">
          <div className="label">High Risk Areas</div>
          <div className="value danger">{summary.high_risk_areas}</div>
        </div>
        <div className="stat-card">
          <div className="label">Avg Monthly Crimes</div>
          <div className="value warning">{summary.avg_monthly_crimes}</div>
        </div>
        <div className="stat-card">
          <div className="label">Top Category</div>
          <div className="value success" style={{ fontSize: '1.2rem' }}>{summary.top_category}</div>
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <h3>Monthly Crime Trends</h3>
          <div className="chart-container">
            <Bar data={trendChart} options={{ responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } } }} />
          </div>
        </div>
        <div className="card">
          <h3>Crime Category Distribution</h3>
          <div className="chart-container">
            <Doughnut data={categoryChart} options={{ responsive: true, maintainAspectRatio: false }} />
          </div>
        </div>
      </div>

      <div className="card">
        <h3>Top Categories</h3>
        <div className="table-wrapper">
          <table>
            <thead>
              <tr>
                <th>Category</th>
                <th>Count</th>
              </tr>
            </thead>
            <tbody>
              {categories.slice(0, 5).map((c) => (
                <tr key={c.category}>
                  <td>{c.category}</td>
                  <td>{c.count}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {summary.recent_alerts.length > 0 && (
        <div className="card">
          <h3>Emerging Hotspot Alerts</h3>
          <ul className="alert-list">
            {summary.recent_alerts.map((alert, i) => (
              <li key={i}>{alert}</li>
            ))}
          </ul>
        </div>
      )}
    </>
  );
}
