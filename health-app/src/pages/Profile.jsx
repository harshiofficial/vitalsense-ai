import { useState } from 'react';
import { clearHistory, getHistory } from '../services/dataStore';
import { updateUserProfile } from '../services/blynkApi';

export default function Profile() {
    const [age, setAge] = useState(() => localStorage.getItem('user_age') || '25');
    const [gender, setGender] = useState(() => localStorage.getItem('user_gender') || 'Male');
    const [name, setName] = useState(() => localStorage.getItem('user_name') || 'User');
    const [saved, setSaved] = useState(false);
    const [cleared, setCleared] = useState(false);
    const history = getHistory();

    const handleSave = () => {
        localStorage.setItem('user_age', age);
        localStorage.setItem('user_gender', gender);
        localStorage.setItem('user_name', name);

        // Sync to Blynk for Python Bridge to consume
        updateUserProfile(age, gender);

        setSaved(true);
        setTimeout(() => setSaved(false), 2000);
    };

    const handleClear = () => {
        clearHistory();
        setCleared(true);
        setTimeout(() => setCleared(false), 2000);
    };

    return (
        <div className="profile-content">
            <h2 style={{ fontSize: '1.2rem', fontWeight: 700, marginBottom: '24px', color: '#1E293B' }}>Profile & Settings</h2>

            {/* User Avatar */}
            <div style={{ background: 'white', borderRadius: '24px', padding: '32px', textAlign: 'center', marginBottom: '24px', boxShadow: '0 4px 20px rgba(0,0,0,0.02)', border: '1px solid #F1F5F9' }}>
                <div style={{
                    width: 100, height: 100, background: '#3B82F6', borderRadius: '50%',
                    margin: '0 auto 16px', display: 'grid', placeItems: 'center',
                    fontSize: '2.5rem', color: 'white', boxShadow: '0 10px 30px rgba(59,130,246,0.3)'
                }}>
                    <span>{name.charAt(0).toUpperCase()}</span>
                </div>
                <h2 style={{ fontSize: '1.5rem', marginBottom: '4px', color: '#1E293B' }}>{name}</h2>
                <p style={{ color: '#64748B' }}>{gender} · {age} years old</p>
            </div>

            {/* User Info Form */}
            <div style={{ background: 'white', borderRadius: '24px', padding: '32px', marginBottom: '24px', boxShadow: '0 4px 20px rgba(0,0,0,0.02)', border: '1px solid #F1F5F9' }}>
                <h3 style={{ marginBottom: '20px', fontSize: '1.1rem', color: '#1E293B' }}>👤 Personal Information</h3>
                <div style={{ marginBottom: '16px' }}>
                    <label style={{ display: 'block', fontSize: '0.8rem', color: '#64748B', marginBottom: '8px', fontWeight: 600 }}>Name</label>
                    <input
                        type="text"
                        value={name}
                        onChange={(e) => setName(e.target.value)}
                        placeholder="Your name"
                        style={{ width: '100%', padding: '12px 16px', borderRadius: '12px', border: '1px solid #E2E8F0', background: '#F8FAFC', fontSize: '0.95rem', outline: 'none', color: '#1E293B' }}
                    />
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
                    <div>
                        <label style={{ display: 'block', fontSize: '0.8rem', color: '#64748B', marginBottom: '8px', fontWeight: 600 }}>Age</label>
                        <input
                            type="number"
                            value={age}
                            onChange={(e) => setAge(e.target.value)}
                            min="1"
                            max="120"
                            style={{ width: '100%', padding: '12px 16px', borderRadius: '12px', border: '1px solid #E2E8F0', background: '#F8FAFC', fontSize: '0.95rem', outline: 'none', color: '#1E293B' }}
                        />
                    </div>
                    <div>
                        <label style={{ display: 'block', fontSize: '0.8rem', color: '#64748B', marginBottom: '8px', fontWeight: 600 }}>Gender</label>
                        <select
                            value={gender}
                            onChange={(e) => setGender(e.target.value)}
                            style={{ width: '100%', padding: '12px 16px', borderRadius: '12px', border: '1px solid #E2E8F0', background: '#F8FAFC', fontSize: '0.95rem', outline: 'none', color: '#1E293B' }}
                        >
                            <option value="Male">Male</option>
                            <option value="Female">Female</option>
                        </select>
                    </div>
                </div>
                <button
                    onClick={handleSave}
                    style={{
                        width: '100%', marginTop: '24px', padding: '16px',
                        background: '#3B82F6', color: 'white', border: 'none',
                        borderRadius: '16px', fontSize: '1rem', fontWeight: 700,
                        cursor: 'pointer', transition: '0.2s', boxShadow: '0 4px 12px rgba(59,130,246,0.3)'
                    }}
                >
                    {saved ? '✓ Saved!' : '💾 Save Profile'}
                </button>
            </div>

            {/* Health Summary */}
            <div style={{ background: 'white', borderRadius: '24px', padding: '32px', marginBottom: '24px', boxShadow: '0 4px 20px rgba(0,0,0,0.02)', border: '1px solid #F1F5F9' }}>
                <h3 style={{ marginBottom: '20px', fontSize: '1.1rem', color: '#1E293B' }}>📊 Health Data Summary</h3>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '12px' }}>
                    <div style={{ background: '#F8FAFC', padding: '16px', borderRadius: '16px', textAlign: 'center' }}>
                        <span style={{ display: 'block', fontSize: '1.5rem', fontWeight: 800, color: '#3B82F6' }}>{history.length}</span>
                        <span style={{ fontSize: '0.7rem', color: '#64748B', fontWeight: 700, textTransform: 'uppercase' }}>Readings</span>
                    </div>
                    <div style={{ background: '#F8FAFC', padding: '16px', borderRadius: '16px', textAlign: 'center' }}>
                        <span style={{ display: 'block', fontSize: '1.5rem', fontWeight: 800, color: '#3B82F6' }}>
                            {history.length > 0 ? Math.round((Date.now() - history[0]?.timestamp) / 3600000) : 0}h
                        </span>
                        <span style={{ fontSize: '0.7rem', color: '#64748B', fontWeight: 700, textTransform: 'uppercase' }}>Tracked</span>
                    </div>
                    <div style={{ background: '#F8FAFC', padding: '16px', borderRadius: '16px', textAlign: 'center' }}>
                        <span style={{ display: 'block', fontSize: '1.5rem', fontWeight: 800, color: '#3B82F6' }}>
                            {history.filter(r => r.anemiaScore > 35).length}
                        </span>
                        <span style={{ fontSize: '0.7rem', color: '#64748B', fontWeight: 700, textTransform: 'uppercase' }}>Alerts</span>
                    </div>
                </div>
            </div>

            {/* Data Management */}
            <div style={{ border: '1px solid #FECACA', background: '#FEF2F2', borderRadius: '24px', padding: '32px' }}>
                <h3 style={{ marginBottom: '12px', fontSize: '1.1rem', color: '#EF4444' }}>⚠️ Data Management</h3>
                <p style={{ color: '#7F1D1D', marginBottom: '16px', fontSize: '0.9rem' }}>Clear all stored health readings. This cannot be undone.</p>
                <button
                    onClick={handleClear}
                    style={{
                        width: '100%', padding: '14px',
                        background: 'white', color: '#EF4444', border: '1px solid #FECACA',
                        borderRadius: '12px', fontSize: '0.9rem', fontWeight: 700,
                        cursor: 'pointer'
                    }}
                >
                    {cleared ? '✓ Cleared!' : '🗑️ Clear All Health Data'}
                </button>
            </div>
        </div>
    );
}
