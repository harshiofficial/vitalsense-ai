import { useState, useEffect } from 'react';
import Dashboard from './pages/Dashboard';
import AnemiaDetection from './pages/AnemiaDetection';
import Trends from './pages/Trends';
import Recommendations from './pages/Recommendations';
import Profile from './pages/Profile';

// Icons
const Icons = {
  Dashboard: () => <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><rect x="3" y="3" width="7" height="7"></rect><rect x="14" y="3" width="7" height="7"></rect><rect x="14" y="14" width="7" height="7"></rect><rect x="3" y="14" width="7" height="7"></rect></svg>,
  Anemia: () => <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M22 12h-4l-3 9L9 3l-3 9H2"></path></svg>,
  Trends: () => <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"></polyline><polyline points="17 6 23 6 23 12"></polyline></svg>,
  Care: () => <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"></path></svg>,
  Profile: () => <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>,
  Logout: () => <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"></path><polyline points="16 17 21 12 16 7"></polyline><line x1="21" y1="12" x2="9" y2="12"></line></svg>,
};

const Sidebar = ({ activeTab, setActiveTab }) => (
  <aside className="sidebar">
    <div className="logo-area">
      <div className="logo-icon">H</div>
      <span>Healthist</span>
    </div>

    <div className="nav-section">
      <div className="nav-label">Main Menu</div>
      <button className={`nav-item ${activeTab === 'dashboard' ? 'active' : ''}`} onClick={() => setActiveTab('dashboard')}>
        <Icons.Dashboard /> <span>Dashboard</span>
      </button>
      <button className={`nav-item ${activeTab === 'anemia' ? 'active' : ''}`} onClick={() => setActiveTab('anemia')}>
        <Icons.Anemia /> <span>Vitals Analysis</span>
      </button>
      <button className={`nav-item ${activeTab === 'trends' ? 'active' : ''}`} onClick={() => setActiveTab('trends')}>
        <Icons.Trends /> <span>Health Trends</span>
      </button>
      <button className={`nav-item ${activeTab === 'recs' ? 'active' : ''}`} onClick={() => setActiveTab('recs')}>
        <Icons.Care /> <span>Care & Advice</span>
      </button>
    </div>

    <div className="nav-section" style={{ marginTop: 'auto' }}>
      <div className="nav-label">Account</div>
      <button className={`nav-item ${activeTab === 'profile' ? 'active' : ''}`} onClick={() => setActiveTab('profile')}>
        <Icons.Profile /> <span>Profile</span>
      </button>
      <button className="nav-item">
        <Icons.Logout /> <span>Logout</span>
      </button>
    </div>
  </aside>
);

const RightPanel = () => {
  const [userName, setUserName] = useState(() => localStorage.getItem('user_name') || 'User');

  // Listen for storage updates (optional, or just rely on refresh)
  useEffect(() => {
    const check = () => setUserName(localStorage.getItem('user_name') || 'User');
    window.addEventListener('storage', check);
    const iv = setInterval(check, 1000); // Polling for simple sync
    return () => {
      window.removeEventListener('storage', check);
      clearInterval(iv);
    };
  }, []);

  return (
    <aside className="right-panel">
      <div className="user-profile-widget">
        <div className="avatar-sm">{userName.charAt(0).toUpperCase()}</div>
        <div style={{ flex: 1 }}>
          <h4 style={{ fontSize: '0.9rem', fontWeight: 700, color: '#1E293B' }}>{userName}</h4>
          <span style={{ fontSize: '0.75rem', color: '#64748B' }}>Patient #4829</span>
        </div>
        <button className="action-btn" style={{ width: 32, height: 32 }}>🔔</button>
      </div>

      <div className="stat-circle-container">
        <h3 style={{ fontSize: '1.1rem', marginBottom: '24px', textAlign: 'left', fontWeight: 700, color: '#1E293B' }}>Health Score</h3>
        <div style={{ position: 'relative', width: 140, height: 140, margin: '0 auto' }}>
          <svg viewBox="0 0 100 100" style={{ transform: 'rotate(-90deg)' }}>
            <circle cx="50" cy="50" r="45" fill="none" stroke="#E2E8F0" strokeWidth="6" />
            <circle cx="50" cy="50" r="45" fill="none" stroke="#3B82F6" strokeWidth="6"
              strokeDasharray="283" strokeDashoffset="70" strokeLinecap="round" />
          </svg>
          <div style={{ position: 'absolute', top: '22%', left: '22%', width: '56%', height: '56%', borderRadius: '50%', overflow: 'hidden', background: '#EFF6FF', display: 'grid', placeItems: 'center', boxShadow: 'inset 0 2px 4px rgba(0,0,0,0.05)' }}>
            <div style={{ textAlign: 'center' }}>
              <span style={{ display: 'block', fontSize: '1.4rem', fontWeight: 800, color: '#3B82F6' }}>75</span>
              <span style={{ fontSize: '0.6rem', color: '#64748B', fontWeight: 700, textTransform: 'uppercase' }}>Good</span>
            </div>
          </div>
        </div>
        <div style={{ background: '#F8FAFC', padding: '16px', borderRadius: '16px', marginTop: '24px', textAlign: 'left' }}>
          <h4 style={{ fontSize: '0.9rem', fontWeight: 700, marginBottom: '4px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <span style={{ width: 8, height: 8, borderRadius: '50%', background: '#10B981' }}></span> Stable Status
          </h4>
          <p style={{ fontSize: '0.8rem', color: '#64748B' }}>Your vitals are stable. Continue monitoring.</p>
        </div>
      </div>

      <div className="stat-chart-box">
        <h4 style={{ fontSize: '0.9rem', marginBottom: '16px', color: '#1E293B', fontWeight: 700 }}>Daily Activity</h4>
        <div style={{ display: 'flex', alignItems: 'flex-end', justifyContent: 'space-between', height: '100px', gap: '8px' }}>
          {[40, 65, 35, 85, 45, 60, 50].map((h, i) => (
            <div key={i} style={{
              width: '100%',
              height: `${h}%`,
              background: i === 3 ? '#3B82F6' : '#E2E8F0',
              borderRadius: '4px'
            }}></div>
          ))}
        </div>
      </div>
    </aside>
  );
};

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard');

  const renderContent = () => {
    switch (activeTab) {
      case 'dashboard': return <Dashboard />;
      case 'anemia': return <AnemiaDetection />;
      case 'trends': return <Trends />;
      case 'recs': return <Recommendations />;
      case 'profile': return <Profile />;
      default: return <Dashboard />;
    }
  };

  return (
    <div className="app-container">
      <Sidebar activeTab={activeTab} setActiveTab={setActiveTab} />

      <main className="main-area">
        <div className="top-bar">
          <div className="search-bar">
            <span style={{ fontSize: '1.2rem', color: '#94A3B8' }}>🔍</span>
            <input type="text" placeholder="Search patients or reports..." style={{ border: 'none', background: 'transparent', outline: 'none', width: '100%', fontSize: '0.9rem', color: '#1E293B' }} />
          </div>
          <div className="user-actions">
            <button className="action-btn">✉️</button>
            <button className="action-btn">🔔</button>
          </div>
        </div>
        {renderContent()}
      </main>

      <RightPanel />

      {/* Mobile Nav Fallback */}
      <nav className="mobile-nav">
        <button onClick={() => setActiveTab('dashboard')} style={{ border: 'none', background: 'none', fontSize: '1.5rem' }}>📊</button>
        <button onClick={() => setActiveTab('anemia')} style={{ border: 'none', background: 'none', fontSize: '1.5rem' }}>🩸</button>
        <button onClick={() => setActiveTab('trends')} style={{ border: 'none', background: 'none', fontSize: '1.5rem' }}>📈</button>
        <button onClick={() => setActiveTab('profile')} style={{ border: 'none', background: 'none', fontSize: '1.5rem' }}>👤</button>
      </nav>
    </div>
  );
}
