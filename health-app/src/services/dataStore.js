// ─────────────────────────────────────────────────────────────
//  LocalStorage-based Data Store for Trend Analysis
//  Persists sensor readings for historical charting
// ─────────────────────────────────────────────────────────────

const STORAGE_KEY = 'healthMonitor_history';
const MAX_RECORDS = 2000; // ~24h at 2s intervals, or ~7 days at 5min intervals

/**
 * Get all stored readings
 * @returns {Array<{ timestamp, heartRate, spo2, temperature, anemiaScore }>}
 */
export function getHistory() {
    try {
        const raw = localStorage.getItem(STORAGE_KEY);
        return raw ? JSON.parse(raw) : [];
    } catch {
        return [];
    }
}

/**
 * Add a new reading to history
 */
export function addReading(data) {
    const history = getHistory();
    history.push({
        timestamp: data.timestamp || Date.now(),
        heartRate: data.heartRate ?? null,
        spo2: data.spo2 ?? null,
        temperature: data.temperature ?? null,
        anemiaScore: data.anemiaScore ?? null,
    });

    // Trim oldest if over limit
    while (history.length > MAX_RECORDS) {
        history.shift();
    }

    try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(history));
    } catch {
        // Storage full — clear half
        const trimmed = history.slice(history.length / 2);
        localStorage.setItem(STORAGE_KEY, JSON.stringify(trimmed));
    }
}

/**
 * Get readings within a time range
 * @param {number} durationMs - Duration in ms to look back from now
 */
export function getHistoryRange(durationMs) {
    const cutoff = Date.now() - durationMs;
    return getHistory().filter((r) => r.timestamp >= cutoff);
}

/**
 * Compute statistics for a given field over a time range
 * @param {string} field - 'heartRate' | 'spo2' | 'temperature' | 'anemiaScore'
 * @param {number} durationMs
 * @returns {{ avg: number, min: number, max: number, count: number }}
 */
export function getStats(field, durationMs) {
    const data = getHistoryRange(durationMs)
        .map((r) => r[field])
        .filter((v) => v !== null && v !== undefined && v > 0);

    if (data.length === 0) return { avg: 0, min: 0, max: 0, count: 0 };

    return {
        avg: data.reduce((a, b) => a + b, 0) / data.length,
        min: Math.min(...data),
        max: Math.max(...data),
        count: data.length,
    };
}

/**
 * Clear all history
 */
export function clearHistory() {
    localStorage.removeItem(STORAGE_KEY);
}

// Time range presets (ms)
export const TIME_RANGES = {
    '1H': 60 * 60 * 1000,
    '6H': 6 * 60 * 60 * 1000,
    '24H': 24 * 60 * 60 * 1000,
    '7D': 7 * 24 * 60 * 60 * 1000,
};
