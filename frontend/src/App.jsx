import { Routes, Route, NavLink } from 'react-router-dom';
import Dashboard from './pages/Dashboard';
import Heatmap from './pages/Heatmap';
import Analytics from './pages/Analytics';
import Predictions from './pages/Predictions';
import Admin from './pages/Admin';

const navItems = [
  { path: '/', label: 'Dashboard', icon: '📊' },
  { path: '/heatmap', label: 'Crime Heatmap', icon: '🗺️' },
  { path: '/analytics', label: 'Analytics', icon: '📈' },
  { path: '/predictions', label: 'Hotspot Prediction', icon: '🎯' },
  { path: '/admin', label: 'Admin Panel', icon: '⚙️' },
];

export default function App() {
  return (
    <div className="app-layout">
      <header className="topbar">
        <div className="topbar-brand">
          <h1>CrimeSpot</h1>
          <p>AI-powered safety monitoring for city operations</p>
        </div>
        <nav className="topbar-nav">
          {navItems.map((item) => (
            <NavLink
              key={item.path}
              to={item.path}
              end={item.path === '/'}
              className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
            >
              <span>{item.icon}</span>
              {item.label}
            </NavLink>
          ))}
        </nav>
        <div className="topbar-meta">
          <span>Live feed connected • 98% uptime</span>
        </div>
      </header>
      <main className="main-content">
      <div className="main-header">
        <div>
          <h1>CrimeSpot Command Center</h1>
          <p>Insights, hotspots, and incident control for safer streets.</p>
        </div>
        <div className="main-meta">
          <span>👋 Good to see you, Analyst</span>
        </div>
      </div>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/heatmap" element={<Heatmap />} />
        <Route path="/analytics" element={<Analytics />} />
        <Route path="/predictions" element={<Predictions />} />
        <Route path="/admin" element={<Admin />} />
      </Routes>
    </main>
  </div>
  );
}
