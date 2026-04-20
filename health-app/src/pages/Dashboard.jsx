import { useState, useEffect } from 'react';
import { fetchAllSensorData, generateDemoData, ANEMIA_TYPES } from '../services/blynkApi';
import { assessAnemiaRisk } from '../services/anemiaEngine';
import { addReading } from '../services/dataStore';

export default function Dashboard() {
    const [data, setData] = useState(null);
    const [risk, setRisk] = useState(null);

    useEffect(() => {
        const load = async () => {
            try {
                let d = await fetchAllSensorData();
                if (!d || !d.online) d = generateDemoData();

                // Safety check before processing
                if (d) {
                    const riskAnalysis = assessAnemiaRisk(d);

                    // Save to history for analytics
                    addReading({
                        ...d,
                        anemiaScore: riskAnalysis.score
                    });

                    setData(d);
                    setRisk(riskAnalysis);
                }
            } catch (e) {
                console.error("Dashboard Load Error:", e);
            }
        };
        load();
        const iv = setInterval(load, 3000);
        return () => clearInterval(iv);
    }, []);

    const fmt = (v) => (v ? Math.round(v) : '--');

    // Healthist Palette
    const COLORS = {
        primary: '#3B82F6',
        success: '#10B981',
        warning: '#F59E0B',
        danger: '#EF4444',
        text: '#1E293B',
        muted: '#64748B'
    };

    return (
        <div className="dashboard-content">
            {/* 1. HERO CARD (Medical Blue Gradient) */}
            <div className="hero-card">
                <div style={{ position: 'relative', zIndex: 2 }}>
                    <div style={{
                        background: 'rgba(255,255,255,0.2)',
                        padding: '6px 12px',
                        borderRadius: '8px',
                        fontSize: '0.75rem',
                        display: 'inline-block',
                        marginBottom: '16px',
                        fontWeight: 700
                    }}>
                        ACTIVE MONITORING
                    </div>
                    <h2 className="hero-title">
                        Your Vitals Are Being<br />
                        Analyzed in Real-Time
                    </h2>
                    <button className="hero-btn">
                        View Full Report <span>→</span>
                    </button>
                </div>
                {/* Medical Pattern (CSS Circles) */}
                <div style={{ position: 'absolute', top: '-20px', right: '-20px', width: 200, height: 200, borderRadius: '50%', border: '40px solid rgba(255,255,255,0.05)' }}></div>
                <div style={{ position: 'absolute', bottom: '-40px', right: '80px', width: 150, height: 150, borderRadius: '50%', border: '20px solid rgba(255,255,255,0.05)' }}></div>
            </div>

            {/* 2. VITALS ROW (3 Cards) */}
            <div className="vitals-row">
                {/* HR */}
                <div className="vital-pill">
                    <div className="vital-header">
                        <div className="vital-icon-box" style={{ background: '#EFF6FF', color: COLORS.primary }}>
                            ❤️
                        </div>
                        <span style={{ fontSize: '0.8rem', color: COLORS.muted, fontWeight: 600 }}>Heart Rate</span>
                    </div>
                    <div>
                        <span className="vital-value">{fmt(data?.heartRate)}</span>
                        <span className="vital-unit">bpm</span>
                    </div>
                    <div style={{ height: '6px', width: '100%', background: '#F1F5F9', borderRadius: '3px', marginTop: 'auto' }}>
                        <div style={{ height: '100%', width: '60%', background: COLORS.primary, borderRadius: '3px' }}></div>
                    </div>
                </div>

                {/* SpO2 */}
                <div className="vital-pill">
                    <div className="vital-header">
                        <div className="vital-icon-box" style={{ background: '#ECFDF5', color: COLORS.success }}>
                            🫁
                        </div>
                        <span style={{ fontSize: '0.8rem', color: COLORS.muted, fontWeight: 600 }}>SpO2</span>
                    </div>
                    <div>
                        <span className="vital-value">{fmt(data?.spo2)}</span>
                        <span className="vital-unit">%</span>
                    </div>
                    <div style={{ height: '6px', width: '100%', background: '#F1F5F9', borderRadius: '3px', marginTop: 'auto' }}>
                        <div style={{ height: '100%', width: '95%', background: COLORS.success, borderRadius: '3px' }}></div>
                    </div>
                </div>

                {/* Hemoglobin */}
                <div className="vital-pill">
                    <div className="vital-header">
                        <div className="vital-icon-box" style={{ background: '#FEF2F2', color: COLORS.danger }}>
                            🩸
                        </div>
                        <span style={{ fontSize: '0.8rem', color: COLORS.muted, fontWeight: 600 }}>Hemoglobin</span>
                    </div>
                    <div>
                        <span className="vital-value">{data?.hemoglobin?.toFixed(1) || '--'}</span>
                        <span className="vital-unit">g/dL</span>
                    </div>
                    <div style={{ height: '6px', width: '100%', background: '#F1F5F9', borderRadius: '3px', marginTop: 'auto' }}>
                        <div style={{ height: '100%', width: '70%', background: COLORS.danger, borderRadius: '3px' }}></div>
                    </div>
                </div>
            </div>

            {/* 3. RECOMMENDATIONS & INSIGHTS */}
            <div className="section-title">
                <span>Clinical Insights</span>
                <button style={{ border: 'none', background: 'transparent', color: COLORS.primary, fontWeight: 600, cursor: 'pointer' }}>View All</button>
            </div>

            <div className="rec-grid">
                {/* Card 1: Risk Status */}
                <div className="rec-card-lg">
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '16px' }}>
                        <div style={{ width: 48, height: 48, borderRadius: '12px', background: '#F8FAFC', display: 'grid', placeItems: 'center', fontSize: '1.5rem' }}>
                            {risk?.riskLevel?.emoji || '🛡️'}
                        </div>
                        <span style={{
                            background: (risk?.riskLevel?.color || COLORS.success) + '15',
                            color: risk?.riskLevel?.color || COLORS.success,
                            padding: '6px 12px',
                            borderRadius: '8px',
                            fontSize: '0.75rem',
                            fontWeight: 700
                        }}>
                            {risk?.riskLevel?.label?.toUpperCase() || 'NORMAL'}
                        </span>
                    </div>
                    <h3>Anemia Risk Assessment</h3>
                    <p>Based on your current SpO2 and Hemoglobin levels, your risk profile is currently <strong>{risk?.riskLevel?.label.toLowerCase()}</strong>.</p>
                </div>

                {/* Card 2: Anemia Type */}
                <div className="rec-card-lg">
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '16px' }}>
                        <div style={{ width: 48, height: 48, borderRadius: '12px', background: '#F8FAFC', display: 'grid', placeItems: 'center', fontSize: '1.5rem' }}>
                            🧬
                        </div>
                        <span style={{
                            background: '#EFF6FF',
                            color: COLORS.primary,
                            padding: '6px 12px',
                            borderRadius: '8px',
                            fontSize: '0.75rem',
                            fontWeight: 700
                        }}>
                            AI CLASSIFICATION
                        </span>
                    </div>
                    <h3>{data?.anemiaType ? ANEMIA_TYPES[data.anemiaType].name : 'Analyzing...'}</h3>
                    <p>Likely classification based on pattern analysis. Consult a doctor for confirmation.</p>
                </div>
            </div>

            {/* 4. RECENT READINGS TABLE */}
            <div className="section-title">
                <span>Recent Vital Readings</span>
            </div>

            <div style={{ overflowX: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'separate', borderSpacing: '0 8px' }}>
                    <thead>
                        <tr>
                            <th style={{ paddingLeft: '24px' }}>Source</th>
                            <th>Sensor Type</th>
                            <th>Value</th>
                            <th>Trend</th>
                            <th>Status</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr style={{ background: 'white', boxShadow: '0 2px 5px rgba(0,0,0,0.02)' }}>
                            <td style={{ padding: '16px 24px', borderTopLeftRadius: '16px', borderBottomLeftRadius: '16px', display: 'flex', alignItems: 'center', gap: '12px' }}>
                                <div style={{ width: 40, height: 40, borderRadius: '10px', background: '#F1F5F9', color: '#64748B', display: 'grid', placeItems: 'center' }}>⌚</div>
                                <div>
                                    <div style={{ fontWeight: 700, fontSize: '0.9rem', color: COLORS.text }}>MAX30100</div>
                                    <div style={{ fontSize: '0.75rem', color: COLORS.muted }}>2 mins ago</div>
                                </div>
                            </td>
                            <td><span style={{ background: '#EFF6FF', color: COLORS.primary, padding: '4px 10px', borderRadius: '6px', fontSize: '0.7rem', fontWeight: 700 }}>OPTICAL</span></td>
                            <td style={{ fontWeight: 700, color: COLORS.text }}>{fmt(data?.heartRate)} bpm</td>
                            <td style={{ color: COLORS.success }}>↗ Stable</td>
                            <td style={{ borderTopRightRadius: '16px', borderBottomRightRadius: '16px' }}>
                                <span style={{ width: 8, height: 8, borderRadius: '50%', background: COLORS.success, display: 'inline-block', marginRight: '8px' }}></span>
                                Active
                            </td>
                        </tr>
                        <tr style={{ background: 'white', boxShadow: '0 2px 5px rgba(0,0,0,0.02)' }}>
                            <td style={{ padding: '16px 24px', borderTopLeftRadius: '16px', borderBottomLeftRadius: '16px', display: 'flex', alignItems: 'center', gap: '12px' }}>
                                <div style={{ width: 40, height: 40, borderRadius: '10px', background: '#F1F5F9', color: '#64748B', display: 'grid', placeItems: 'center' }}>🌡️</div>
                                <div>
                                    <div style={{ fontWeight: 700, fontSize: '0.9rem', color: COLORS.text }}>MLX90614</div>
                                    <div style={{ fontSize: '0.75rem', color: COLORS.muted }}>2 mins ago</div>
                                </div>
                            </td>
                            <td><span style={{ background: '#FFF7ED', color: COLORS.warning, padding: '4px 10px', borderRadius: '6px', fontSize: '0.7rem', fontWeight: 700 }}>IR THERMAL</span></td>
                            <td style={{ fontWeight: 700, color: COLORS.text }}>{data?.temperature?.toFixed(1)}°F</td>
                            <td style={{ color: COLORS.success }}>→ Normal</td>
                            <td style={{ borderTopRightRadius: '16px', borderBottomRightRadius: '16px' }}>
                                <span style={{ width: 8, height: 8, borderRadius: '50%', background: COLORS.success, display: 'inline-block', marginRight: '8px' }}></span>
                                Active
                            </td>
                        </tr>
                    </tbody>
                </table>
            </div>
        </div>
    );
}
