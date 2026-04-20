import { useState, useEffect } from 'react';
import { fetchAllSensorData, generateDemoData } from '../services/blynkApi';
import { assessAnemiaRisk } from '../services/anemiaEngine';
import { getRecommendations, ANEMIA_DIET_TIPS } from '../services/recommendations';

const PRIORITY_ORDER = { critical: 0, high: 1, medium: 2, normal: 3 };

export default function Recommendations() {
    const [recs, setRecs] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetch = async () => {
            let sensorData;
            try {
                sensorData = await fetchAllSensorData();
                if (!sensorData.online) sensorData = generateDemoData();
            } catch {
                sensorData = generateDemoData();
            }
            const result = assessAnemiaRisk(sensorData);
            const recommendations = getRecommendations(sensorData, result);
            recommendations.sort((a, b) => (PRIORITY_ORDER[a.priority] ?? 99) - (PRIORITY_ORDER[b.priority] ?? 99));
            setRecs(recommendations);
            setLoading(false);
        };
        fetch();
        const iv = setInterval(fetch, 10000);
        return () => clearInterval(iv);
    }, []);

    return (
        <div className="recs-content">
            <h2 style={{ fontSize: '1.2rem', fontWeight: 700, marginBottom: '24px', color: '#1E293B' }}>Personalized Guidance</h2>

            {loading ? (
                <div style={{ textAlign: 'center', padding: '40px' }}>Analyzing...</div>
            ) : (
                <>
                    {/* Recommendation Cards */}
                    <div className="rec-grid" style={{ marginBottom: '40px' }}>
                        {recs.map((rec, i) => (
                            <div key={i} className="rec-card-lg">
                                <div style={{
                                    background: rec.color + '15',
                                    color: rec.color,
                                    width: 44, height: 44,
                                    borderRadius: '12px',
                                    display: 'grid', placeItems: 'center',
                                    fontSize: '1.2rem', marginBottom: '16px'
                                }}>
                                    {rec.icon}
                                </div>
                                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                                    <span style={{
                                        fontSize: '0.7rem', fontWeight: 700, textTransform: 'uppercase',
                                        color: '#64748B', letterSpacing: '0.5px'
                                    }}>{rec.category}</span>
                                    {rec.priority === 'high' && (
                                        <span style={{ fontSize: '0.7rem', color: '#EF4444', fontWeight: 700 }}>⚠️ Critical</span>
                                    )}
                                </div>
                                <h3 style={{ fontSize: '1rem', marginBottom: '8px', lineHeight: '1.4', color: '#1E293B' }}>{rec.text}</h3>
                                <p style={{ fontSize: '0.85rem', color: '#64748B', lineHeight: '1.6' }}>{rec.subtext}</p>
                            </div>
                        ))}
                    </div>

                    {/* Diet Section */}
                    <div className="section-title">
                        <span>🥗 Anti-Anemia Diet Guide</span>
                    </div>

                    <div className="diet-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '16px', marginBottom: '40px' }}>
                        {ANEMIA_DIET_TIPS.map((tip, i) => (
                            <div key={i} style={{
                                background: 'white', padding: '20px', borderRadius: '20px',
                                display: 'flex', alignItems: 'center', gap: '20px',
                                border: '1px solid #F1F5F9',
                                boxShadow: '0 4px 12px rgba(0,0,0,0.02)'
                            }}>
                                <span style={{ fontSize: '2rem', background: '#F8FAFC', padding: '12px', borderRadius: '12px' }}>{tip.icon}</span>
                                <div>
                                    <strong style={{ display: 'block', fontSize: '0.95rem', marginBottom: '4px', color: '#1E293B' }}>{tip.food}</strong>
                                    <p style={{ fontSize: '0.8rem', color: '#64748B', lineHeight: '1.4' }}>{tip.benefit}</p>
                                </div>
                            </div>
                        ))}
                    </div>

                    {/* Emergency Card */}
                    <div style={{ background: '#FEF2F2', borderRadius: '24px', padding: '32px', border: '1px solid #FECACA' }}>
                        <h3 style={{ fontSize: '1.2rem', marginBottom: '16px', color: '#DC2626', display: 'flex', alignItems: 'center', gap: '12px' }}>
                            <span>🏥</span> When to Seek Emergency Care
                        </h3>
                        <ul style={{ paddingLeft: '24px', lineHeight: '2', color: '#7F1D1D', fontSize: '0.95rem' }}>
                            <li>SpO2 drops below 90% persistently</li>
                            <li>Heart rate stays above 130 bpm at rest</li>
                            <li>Dizziness, fainting, or severe fatigue</li>
                            <li>Chest pain or shortness of breath</li>
                            <li>Unusually pale skin, lips, or nail beds</li>
                        </ul>
                    </div>
                </>
            )}
        </div>
    );
}
