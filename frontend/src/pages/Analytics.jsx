import { useEffect, useState } from 'react';
import { Chart as ChartJS, CategoryScale, LinearScale, BarElement, LineElement, PointElement, ArcElement, Title, Tooltip, Legend } from 'chart.js';
import { Bar, Line, Doughnut } from 'react-chartjs-2';
import { getAreas, getCategories, getYearlyTrends, getPredictions, getTemporal } from '../services/api';

ChartJS.register(CategoryScale, LinearScale, BarElement, LineElement, PointElement, ArcElement, Title, Tooltip, Legend);

export default function Analytics() {
  const [areas, setAreas] = useState([]);
  const [categories, setCategories] = useState([]);
  const [yearly, setYearly] = useState([]);
  const [hourly, setHourly] = useState([]);
  const [weekday, setWeekday] = useState([]);
  const [predictions, setPredictions] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      getAreas(), getCategories(), getYearlyTrends(),
      getTemporal('hour'), getTemporal('weekday'), getPredictions(),
    ])
      .then(([areaRes, catRes, yearRes, hourRes, dayRes, predictionRes]) => {
        setAreas(areaRes.data);
        setCategories(catRes.data);
        setYearly(yearRes.data);
        setHourly(hourRes.data);
        setWeekday(dayRes.data);
        setPredictions(predictionRes.data);
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="loading">Loading analytics...</div>;

  const areaChart = {
    labels: areas.map((a) => a.area),
    datasets: [{
      label: 'Crime Count',
      data: areas.map((a) => a.count),
      backgroundColor: 'rgba(59, 130, 246, 0.7)',
    }],
  };

  const yearlyChart = {
    labels: yearly.map((y) => y.period),
    datasets: [{
      label: 'Yearly Crimes',
      data: yearly.map((y) => y.count),
      borderColor: '#3b82f6',
      backgroundColor: 'rgba(59, 130, 246, 0.1)',
      fill: true,
      tension: 0.3,
    }],
  };

  const hourChart = {
    labels: hourly.map((h) => `${h.label}:00`),
    datasets: [{
      label: 'Crimes by Hour',
      data: hourly.map((h) => h.count),
      backgroundColor: 'rgba(239, 68, 68, 0.6)',
    }],
  };

  const dayChart = {
    labels: weekday.map((d) => d.label),
    datasets: [{
      label: 'Crimes by Day',
      data: weekday.map((d) => d.count),
      backgroundColor: 'rgba(34, 197, 94, 0.6)',
    }],
  };

  const riskCounts = predictions.reduce(
    (acc, item) => {
      acc[item.risk_level] = (acc[item.risk_level] || 0) + 1;
      return acc;
    },
    { High: 0, Medium: 0, Low: 0 }
  );

  const riskChart = {
    labels: ['High', 'Medium', 'Low'],
    datasets: [{
      data: [riskCounts.High, riskCounts.Medium, riskCounts.Low],
      backgroundColor: ['#ef4444', '#f59e0b', '#22c55e'],
    }],
  };

  return (
    <>
      <div className="page-header">
        <h2>Crime Analytics</h2>
        <p>Area-wise comparison, temporal patterns, and category analysis</p>
      </div>

      <div className="grid-2">
        <div className="card">
          <h3>Area-wise Crime Comparison</h3>
          <div className="chart-container">
            <Bar data={areaChart} options={{ responsive: true, maintainAspectRatio: false, indexAxis: 'y', plugins: { legend: { display: false } } }} />
          </div>
        </div>
        <div className="card">
          <h3>Yearly Crime Statistics</h3>
          <div className="chart-container">
            <Line data={yearlyChart} options={{ responsive: true, maintainAspectRatio: false }} />
          </div>
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <h3>Time of Day Pattern</h3>
          <div className="chart-container">
            <Bar data={hourChart} options={{ responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } } }} />
          </div>
        </div>
        <div className="card">
          <h3>Day of Week Pattern</h3>
          <div className="chart-container">
            <Bar data={dayChart} options={{ responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } } }} />
          </div>
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <h3>Risk Distribution</h3>
          <div className="chart-container">
            <Doughnut data={riskChart} options={{ responsive: true, maintainAspectRatio: false, plugins: { legend: { position: 'bottom' } } }} />
          </div>
        </div>
        <div className="card">
          <h3>Category Breakdown</h3>
          <table>
            <thead>
              <tr>
                <th>Category</th>
                <th>Count</th>
                <th>Percentage</th>
              </tr>
            </thead>
            <tbody>
              {categories.map((c) => (
                <tr key={c.category}>
                  <td>{c.category}</td>
                  <td>{c.count}</td>
                  <td>{c.percentage}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </>
  );
}
