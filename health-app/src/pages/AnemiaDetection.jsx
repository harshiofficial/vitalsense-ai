import { useState, useEffect } from 'react';
import { fetchAllSensorData, generateDemoData } from '../services/blynkApi';
import { assessAnemiaRisk } from '../services/anemiaEngine';

export default function AnemiaDetection() {
    const [data, setData] = useState(null);
    const [result, setResult] = useState(null);

    useEffect(() => {
        const load = async () => {
            let d = await fetchAllSensorData();
            if (!d.online) d = generateDemoData();
            setData(d);
            setResult(assessAnemiaRisk(d));
        };
        load();
        const iv = setInterval(load, 3000);
        return () => clearInterval(iv);
    }, []);

    const getGaugeRotation = (score) => {
        const val = Math.min(Math.max(score, 0), 100);
        return -90 + (val / 100) * 180;
    };

    return (
        <div className="anemia-page-content">
            <h2 style={{ fontSize: '1.2rem', fontWeight: 700, marginBottom: '24px', color: '#1E293B' }}>Vitals Analysis</h2>

            {/* Risk Gauge */}
            {result && (
                <div className="rec-card-lg" style={{ textAlign: 'center', marginBottom: '24px' }}>
                    <div className="risk-gauge" style={{ position: 'relative', width: 220, height: 120, margin: '0 auto' }}>
                        <svg viewBox="0 0 200 120" style={{ width: '100%', overflow: 'visible' }}>
                            {/* Background arc */}
                            <path d="M20 100 A 80 80 0 0 1 180 100" fill="none" stroke="#F1F5F9" strokeWidth="20" strokeLinecap="round" />
                            {/* Value arc */}
                            <path d="M20 100 A 80 80 0 0 1 180 100" fill="none" stroke={result.riskLevel.color} strokeWidth="20" strokeLinecap="round"
                                strokeDasharray="251" strokeDashoffset={251 - (Math.min(result.score, 100) / 100) * 251}
                            />
                            {/* Text */}
                            <text x="100" y="90" textAnchor="middle" fontSize="32" fontWeight="800" fill="#1E293B">
                                {result.score.toFixed(0)}
                            </text>
                            <text x="100" y="115" textAnchor="middle" fontSize="12" fill="#64748B">RISK SCORE</text>
                        </svg>
                    </div>

                    <div style={{ marginTop: '20px', display: 'flex', justifyContent: 'center', gap: '8px' }}>
                        <span style={{
                            background: result.riskLevel.color, color: 'white',
                            padding: '6px 16px', borderRadius: '20px', fontWeight: 700, fontSize: '0.9rem',
                            boxShadow: `0 4px 12px ${result.riskLevel.color}40`
                        }}>
                            {result.riskLevel.emoji} {result.riskLevel.label}
                        </span>
                    </div>

                    <div style={{ marginTop: '32px', textAlign: 'left', background: '#F8FAFC', padding: '20px', borderRadius: '16px' }}>
                        <h4 style={{ fontSize: '0.9rem', marginBottom: '8px', color: '#1E293B' }}>Analysis Summary</h4>
                        <p style={{ fontSize: '0.9rem', color: '#64748B', lineHeight: '1.6' }}>
                            {result.advice}
                        </p>
                    </div>
                </div>
            )}

            {/* Contributing Factors */}
            <div className="section-title">
                <span>Contributing Factors</span>
            </div>

            <div className="rec-grid">
                {[
                    { label: 'SpO2', val: data?.spo2, unit: '%', ideal: '>95%', color: '#10B981' },
                    { label: 'Heart Rate', val: data?.heartRate, unit: 'bpm', ideal: '60-100', color: '#3B82F6' },
                    { label: 'Temp', val: data?.temp, unit: '°F', ideal: '97-99', color: '#F59E0B' },
                    { label: 'Hb Level', val: data?.hemoglobin?.toFixed(1), unit: 'g/dL', ideal: '12-16', color: '#EF4444' }
                ].map((item, i) => (
                    <div key={i} className="rec-card-lg" style={{ borderLeft: `4px solid ${item.color}` }}>
                        <h4 style={{ fontSize: '0.8rem', color: '#64748B', textTransform: 'uppercase' }}>{item.label}</h4>
                        <div style={{ fontSize: '1.5rem', fontWeight: 800, color: '#1E293B', margin: '4px 0' }}>
                            {item.val || '--'} <span style={{ fontSize: '0.9rem', color: '#94A3B8', fontWeight: 500 }}>{item.unit}</span>
                        </div>
                        <div style={{ fontSize: '0.75rem', color: '#64748B', background: '#F1F5F9', padding: '4px 8px', borderRadius: '6px', width: 'fit-content' }}>
                            Normal: {item.ideal}
                        </div>
                    </div>
                ))}
            </div>

            {/* Hemoglobin Display */}
            {data?.hemoglobin > 0 && (
                <div className="rec-card-lg" style={{ marginBottom: '24px', background: 'linear-gradient(135deg, #1E293B 0%, #0F172A 100%)', color: 'white', border: 'none' }}>
                    <h2 style={{ fontSize: '1.1rem', marginBottom: '16px', color: '#94A3B8' }}>Predicted Hemoglobin Level</h2>
                    <div className="hb-display" style={{ boxShadow: 'none', padding: 0 }}>
                        <div className="hb-value-large" style={{ fontSize: '3.5rem', color: 'white', fontWeight: 800 }}>{data.hemoglobin.toFixed(1)}</div>
                        <div className="hb-unit-large" style={{ color: '#94A3B8' }}>g/dL</div>
                        <div className="hb-bar-container" style={{ background: 'rgba(255,255,255,0.1)', height: 8, marginTop: 16 }}>
                            <div className="hb-bar-bg">
                                <div className="hb-bar-fill" style={{
                                    width: `${Math.min((data.hemoglobin / 20) * 100, 100)}%`,
                                    background: '#EF4444',
                                    borderRadius: 4
                                }}></div>
                            </div>
                        </div>
                        <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '8px', fontSize: '0.75rem', color: '#64748B' }}>
                            <span>0</span>
                            <span>Normal Range: 12-16</span>
                            <span>20+</span>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
