import { useState, useEffect } from 'react';
import {
    LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Area, AreaChart,
} from 'recharts';
import { getHistoryRange, getStats, TIME_RANGES } from '../services/dataStore';

// Healthist Palette
const METRICS = [
    { key: 'heartRate', label: 'Heart Rate', unit: 'bpm', color: '#EF4444', icon: '❤️', bg: '#FEF2F2' },
    { key: 'spo2', label: 'SpO2', unit: '%', color: '#3B82F6', icon: '🫁', bg: '#EFF6FF' },
    { key: 'temperature', label: 'Temperature', unit: '°F', color: '#F59E0B', icon: '🌡️', bg: '#FFF7ED' }, // Using F per dashboard
    { key: 'anemiaScore', label: 'Risk Score', unit: '/100', color: '#8B5CF6', icon: '🛡️', bg: '#F5F3FF' },
];

export default function Trends() {
    const [range, setRange] = useState('1H');
    const [chartData, setChartData] = useState([]);
    const [stats, setStats] = useState({});

    useEffect(() => {
        const load = () => {
            const ms = TIME_RANGES[range];
            const raw = getHistoryRange(ms);

            // Downsample for perf: max ~100 points
            const step = Math.max(1, Math.floor(raw.length / 100));
            const sampled = raw.filter((_, i) => i % step === 0).map((r) => ({
                ...r,
                temperature: r.temperature * 9 / 5 + 32, // Convert to F for display consistency
                time: new Date(r.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
            }));
            setChartData(sampled);

            const s = {};
            METRICS.forEach((m) => {
                s[m.key] = getStats(m.key, ms);
                if (m.key === 'temperature' && s[m.key].count > 0) {
                    s[m.key].avg = s[m.key].avg * 9 / 5 + 32;
                    s[m.key].min = s[m.key].min * 9 / 5 + 32;
                    s[m.key].max = s[m.key].max * 9 / 5 + 32;
                }
            });
            setStats(s);
        };
        load();
        const iv = setInterval(load, 10000);
        return () => clearInterval(iv);
    }, [range]);

    return (
        <div className="trends-content">
            {/* Header & Range Selector */}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
                <h2 style={{ fontSize: '1.2rem', fontWeight: 700, color: '#1E293B' }}>Health Trends</h2>
                <div className="range-selector" style={{ background: '#E2E8F0', padding: '4px', borderRadius: '12px', display: 'flex', gap: '4px' }}>
                    {Object.keys(TIME_RANGES).map((r) => (
                        <button
                            key={r}
                            className={`range-btn ${range === r ? 'active' : ''}`}
                            onClick={() => setRange(r)}
                            style={{
                                padding: '6px 12px',
                                border: 'none',
                                borderRadius: '8px',
                                background: range === r ? 'white' : 'transparent',
                                color: range === r ? '#1E293B' : '#64748B',
                                fontWeight: 700,
                                cursor: 'pointer',
                                boxShadow: range === r ? '0 2px 4px rgba(0,0,0,0.05)' : 'none',
                                transition: '0.2s',
                                fontSize: '0.8rem'
                            }}
                        >
                            {r}
                        </button>
                    ))}
                </div>
            </div>

            {chartData.length === 0 ? (
                <div className="empty-state" style={{ textAlign: 'center', padding: '60px', background: 'white', borderRadius: '24px', border: '1px solid #F1F5F9' }}>
                    <span style={{ fontSize: '3rem', display: 'block', marginBottom: '16px', color: '#CBD5E1' }}>📊</span>
                    <h3 style={{ fontSize: '1.2rem', marginBottom: '8px', color: '#1E293B' }}>No Trend Data</h3>
                    <p style={{ color: '#64748B' }}>Charts will populate as sensor data is received.</p>
                </div>
            ) : (
                <div style={{ display: 'grid', gridTemplateColumns: '1fr', gap: '24px' }}>
                    {METRICS.map((metric) => (
                        <div key={metric.key} className="rec-card-lg" style={{ background: 'white', borderRadius: '24px', padding: '24px', boxShadow: '0 4px 20px rgba(0,0,0,0.02)', border: '1px solid #F1F5F9' }}>
                            <div className="chart-header" style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '20px' }}>
                                <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                                    <div style={{ width: 36, height: 36, borderRadius: '8px', background: metric.bg, color: metric.color, display: 'grid', placeItems: 'center', fontSize: '1.2rem' }}>
                                        {metric.icon}
                                    </div>
                                    <h3 style={{ fontSize: '1rem', fontWeight: 700, color: '#1E293B' }}>
                                        {metric.label}
                                    </h3>
                                </div>
                                {stats[metric.key] && stats[metric.key].count > 0 && (
                                    <div className="stat-pills" style={{ display: 'flex', gap: '8px' }}>
                                        <span style={{ background: '#F8FAFC', padding: '4px 8px', borderRadius: '6px', fontSize: '0.75rem', color: '#64748B', border: '1px solid #E2E8F0' }}>
                                            Avg: <strong style={{ color: '#1E293B' }}>{stats[metric.key].avg.toFixed(1)}</strong>
                                        </span>
                                        <span style={{ background: '#F8FAFC', padding: '4px 8px', borderRadius: '6px', fontSize: '0.75rem', color: '#64748B', border: '1px solid #E2E8F0' }}>
                                            Max: <strong style={{ color: '#1E293B' }}>{stats[metric.key].max.toFixed(1)}</strong>
                                        </span>
                                    </div>
                                )}
                            </div>
                            <div className="chart-container" style={{ height: 200 }}>
                                <ResponsiveContainer width="100%" height="100%">
                                    <AreaChart data={chartData}>
                                        <defs>
                                            <linearGradient id={`grad-${metric.key}`} x1="0" y1="0" x2="0" y2="1">
                                                <stop offset="5%" stopColor={metric.color} stopOpacity={0.2} />
                                                <stop offset="95%" stopColor={metric.color} stopOpacity={0} />
                                            </linearGradient>
                                        </defs>
                                        <CartesianGrid strokeDasharray="3 3" stroke="#F1F5F9" vertical={false} />
                                        <XAxis
                                            dataKey="time"
                                            stroke="#CBD5E1"
                                            tick={{ fill: '#94A3B8', fontSize: 11 }}
                                            tickLine={false}
                                            axisLine={false}
                                            minTickGap={30}
                                        />
                                        <YAxis
                                            stroke="#CBD5E1"
                                            tick={{ fill: '#94A3B8', fontSize: 11 }}
                                            tickLine={false}
                                            axisLine={false}
                                            width={30}
                                        />
                                        <Tooltip
                                            contentStyle={{
                                                background: '#FFFFFF',
                                                border: '1px solid #E2E8F0',
                                                borderRadius: '12px',
                                                boxShadow: '0 10px 30px rgba(0,0,0,0.05)',
                                                color: '#1E293B',
                                            }}
                                            itemStyle={{ color: '#1E293B', fontWeight: 600 }}
                                        />
                                        <Area
                                            type="monotone"
                                            dataKey={metric.key}
                                            stroke={metric.color}
                                            strokeWidth={2}
                                            fill={`url(#grad-${metric.key})`}
                                            activeDot={{ r: 6, fill: metric.color, stroke: 'white', strokeWidth: 2 }}
                                        />
                                    </AreaChart>
                                </ResponsiveContainer>
                            </div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}
