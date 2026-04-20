// ─────────────────────────────────────────────────────────────
//  Anemia Detection Engine
//  Uses SpO2 + HR pattern analysis to assess anemia risk
// ─────────────────────────────────────────────────────────────

/**
 * Risk levels with metadata
 */
export const RISK_LEVELS = {
    NORMAL: { level: 0, label: 'Normal', color: '#00e676', emoji: '✅', advice: 'Your blood oxygen and heart rate are within healthy ranges.' },
    MILD: { level: 1, label: 'Mild', color: '#ffea00', emoji: '⚠️', advice: 'Slightly low SpO2 detected. Monitor closely and stay hydrated.' },
    MODERATE: { level: 2, label: 'Moderate', color: '#ff9100', emoji: '🔶', advice: 'Moderate risk indicators. Consider consulting a healthcare provider.' },
    SEVERE: { level: 3, label: 'Severe', color: '#ff1744', emoji: '🚨', advice: 'Critical values detected. Seek medical attention immediately.' },
};

/**
 * Analyze SpO2 for anemia indicators
 * Lower SpO2 can indicate reduced hemoglobin oxygen-carrying capacity
 *
 * @param {number} spo2 - Blood oxygen saturation (%)
 * @returns {number} Score 0 – 100 (higher = more risk)
 */
function analyzeSpO2(spo2) {
    if (spo2 === null || spo2 === undefined || spo2 <= 0) return 0;
    if (spo2 >= 97) return 0;
    if (spo2 >= 95) return 15;
    if (spo2 >= 93) return 35;
    if (spo2 >= 90) return 60;
    if (spo2 >= 85) return 80;
    return 100;
}

/**
 * Analyze Heart Rate for compensatory tachycardia
 * In anemia, the heart beats faster to compensate for low oxygen
 *
 * @param {number} hr - Heart rate (bpm)
 * @returns {number} Score 0 – 100
 */
function analyzeHeartRate(hr) {
    if (hr === null || hr === undefined || hr <= 0) return 0;
    if (hr <= 100) return 0;
    if (hr <= 110) return 20;
    if (hr <= 120) return 40;
    if (hr <= 130) return 65;
    if (hr <= 140) return 80;
    return 100;
}

/**
 * Analyze temperature — low-grade fever can accompany severe anemia
 *
 * @param {number} temp - Body temperature (°C)
 * @returns {number} Score 0 – 100
 */
function analyzeTemperature(temp) {
    if (temp === null || temp === undefined || temp <= 0) return 0;
    if (temp >= 35.5 && temp <= 37.2) return 0;
    if (temp > 37.2 && temp <= 37.8) return 15;
    if (temp > 37.8 && temp <= 38.5) return 35;
    if (temp > 38.5) return 55;
    if (temp < 35.5 && temp >= 35.0) return 20;
    if (temp < 35.0) return 40;
    return 0;
}

/**
 * Main anemia risk assessment
 *
 * @param {{ heartRate: number, spo2: number, temperature: number }} data
 * @returns {{ riskLevel: object, score: number, breakdown: object, factors: string[] }}
 */
export function assessAnemiaRisk(data) {
    const { heartRate, spo2, temperature } = data;

    const spo2Score = analyzeSpO2(spo2);
    const hrScore = analyzeHeartRate(heartRate);
    const tempScore = analyzeTemperature(temperature);

    // Weighted composite score: SpO2 is the strongest indicator
    const compositeScore = Math.round(
        spo2Score * 0.50 +
        hrScore * 0.35 +
        tempScore * 0.15
    );

    // Determine risk level
    let riskLevel;
    if (compositeScore <= 15) riskLevel = RISK_LEVELS.NORMAL;
    else if (compositeScore <= 35) riskLevel = RISK_LEVELS.MILD;
    else if (compositeScore <= 60) riskLevel = RISK_LEVELS.MODERATE;
    else riskLevel = RISK_LEVELS.SEVERE;

    // Build human-readable factors
    const factors = [];
    if (spo2 !== null && spo2 > 0) {
        if (spo2 < 95) factors.push(`Low SpO2 (${spo2.toFixed(1)}%)`);
        else factors.push(`SpO2 normal (${spo2.toFixed(1)}%)`);
    }
    if (heartRate !== null && heartRate > 0) {
        if (heartRate > 100) factors.push(`Elevated HR (${heartRate.toFixed(0)} bpm) — possible compensatory tachycardia`);
        else factors.push(`HR normal (${heartRate.toFixed(0)} bpm)`);
    }
    if (temperature !== null && temperature > 0) {
        if (temperature > 37.5) factors.push(`Elevated temp (${temperature.toFixed(1)}°C)`);
        else if (temperature < 35.5) factors.push(`Low temp (${temperature.toFixed(1)}°C)`);
        else factors.push(`Temp normal (${temperature.toFixed(1)}°C)`);
    }

    return {
        riskLevel,
        score: compositeScore,
        breakdown: {
            spo2: { value: spo2, score: spo2Score },
            heartRate: { value: heartRate, score: hrScore },
            temperature: { value: temperature, score: tempScore },
        },
        factors,
    };
}

/**
 * Get trend-based anemia insight from historical scores
 * @param {number[]} scores - Array of recent composite scores
 * @returns {string}
 */
export function getTrendInsight(scores) {
    if (!scores || scores.length < 3) return 'Not enough data for trend analysis.';
    const recent = scores.slice(-5);
    const avg = recent.reduce((a, b) => a + b, 0) / recent.length;
    const first = recent[0];
    const last = recent[recent.length - 1];

    if (last > first + 10) return '📈 Risk is increasing. Monitor closely.';
    if (last < first - 10) return '📉 Risk is decreasing. Positive trend!';
    if (avg > 50) return '⚠️ Consistently elevated risk. Consult a doctor.';
    return '➡️ Risk is stable.';
}
