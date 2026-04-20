// ─────────────────────────────────────────────────────────────
//  Smart Recommendation Engine
//  Context-aware health, activity, and dietary recommendations
// ─────────────────────────────────────────────────────────────

/**
 * Generate activity recommendations based on current health data
 * @param {{ heartRate: number, spo2: number, temperature: number }} data
 * @param {{ riskLevel: object, score: number }} anemiaResult
 * @returns {Array<{ icon: string, title: string, description: string, category: string, priority: string }>}
 */
export function getRecommendations(data, anemiaResult) {
    const recs = [];
    const { heartRate, spo2, temperature } = data;
    const riskScore = anemiaResult?.score ?? 0;
    const riskLabel = anemiaResult?.riskLevel?.label ?? 'Normal';

    // ── Critical Alerts ──────────────────────────────────────
    if (spo2 !== null && spo2 > 0 && spo2 < 90) {
        recs.push({
            icon: '🚨',
            title: 'Critically Low Blood Oxygen',
            description: `SpO2 is at ${spo2.toFixed(1)}%. Seek emergency medical attention immediately. Do not engage in any physical activity.`,
            category: 'Medical Alert',
            priority: 'critical',
        });
    }

    if (heartRate !== null && heartRate > 140) {
        recs.push({
            icon: '🚨',
            title: 'Dangerously High Heart Rate',
            description: `Heart rate is at ${heartRate.toFixed(0)} bpm. Rest immediately and seek medical help if symptoms persist.`,
            category: 'Medical Alert',
            priority: 'critical',
        });
    }

    if (temperature !== null && temperature > 39) {
        recs.push({
            icon: '🌡️',
            title: 'High Fever Detected',
            description: `Body temperature is ${temperature.toFixed(1)}°C. Stay hydrated, rest, and consider fever-reducing medication. Consult a doctor if it persists.`,
            category: 'Medical Alert',
            priority: 'critical',
        });
    }

    // ── Anemia-Specific Recommendations ──────────────────────
    if (riskScore > 35) {
        recs.push({
            icon: '🩸',
            title: 'Iron-Rich Diet Recommended',
            description: 'Increase intake of spinach, lentils, red meat, and fortified cereals. Pair with vitamin C foods (citrus, tomatoes) to boost iron absorption.',
            category: 'Diet',
            priority: 'high',
        });
        recs.push({
            icon: '💊',
            title: 'Consider Iron Supplements',
            description: 'Talk to your doctor about iron or B12 supplements. Avoid taking with tea/coffee as they inhibit absorption.',
            category: 'Medical Care',
            priority: 'high',
        });
    }

    if (riskScore > 50) {
        recs.push({
            icon: '🏥',
            title: 'Complete Blood Count (CBC) Test',
            description: 'Your risk indicators suggest getting a CBC blood test to check hemoglobin, hematocrit, and red blood cell count.',
            category: 'Medical Care',
            priority: 'high',
        });
    }

    // ── Activity Recommendations (based on current state) ────
    if (riskLabel === 'Normal' && heartRate > 0 && heartRate <= 100) {
        recs.push({
            icon: '🏃',
            title: 'Light to Moderate Exercise',
            description: 'Your vitals look great! Consider 30 minutes of brisk walking, cycling, or swimming today.',
            category: 'Activity',
            priority: 'normal',
        });
        recs.push({
            icon: '🧘',
            title: 'Mindfulness & Stretching',
            description: 'Try 10 minutes of yoga or meditation to maintain heart rate variability and reduce stress.',
            category: 'Wellness',
            priority: 'normal',
        });
    } else if (riskLabel === 'Mild') {
        recs.push({
            icon: '🚶',
            title: 'Light Walking Only',
            description: 'Stick to light activities like a gentle walk. Avoid strenuous exercise until SpO2 and HR stabilize.',
            category: 'Activity',
            priority: 'medium',
        });
    } else if (riskLabel === 'Moderate' || riskLabel === 'Severe') {
        recs.push({
            icon: '🛋️',
            title: 'Rest and Recovery',
            description: 'Avoid physical exertion. Focus on rest, hydration, and deep breathing exercises.',
            category: 'Activity',
            priority: 'high',
        });
    }

    // ── General Hydration ────────────────────────────────────
    recs.push({
        icon: '💧',
        title: 'Stay Hydrated',
        description: 'Drink at least 2–3 liters of water daily. Proper hydration supports oxygen transport and circulation.',
        category: 'Wellness',
        priority: 'normal',
    });

    // ── Sleep Recommendation ─────────────────────────────────
    const hour = new Date().getHours();
    if (hour >= 22 || hour < 6) {
        recs.push({
            icon: '😴',
            title: 'Time to Sleep',
            description: 'Quality sleep is essential for hemoglobin production and recovery. Aim for 7–9 hours tonight.',
            category: 'Wellness',
            priority: 'normal',
        });
    }

    return recs;
}

/**
 * Get dietary suggestions specific to anemia
 */
export const ANEMIA_DIET_TIPS = [
    { food: 'Spinach & Kale', benefit: 'Rich in iron and folate', icon: '🥬' },
    { food: 'Red Meat & Liver', benefit: 'Highest bioavailable heme iron', icon: '🥩' },
    { food: 'Lentils & Beans', benefit: 'Plant-based iron + protein', icon: '🫘' },
    { food: 'Citrus Fruits', benefit: 'Vitamin C boosts iron absorption', icon: '🍊' },
    { food: 'Eggs', benefit: 'Iron, B12, and folate', icon: '🥚' },
    { food: 'Fortified Cereals', benefit: 'Iron and B-vitamin fortified', icon: '🥣' },
    { food: 'Nuts & Seeds', benefit: 'Iron, zinc, and healthy fats', icon: '🥜' },
    { food: 'Beetroot', benefit: 'Increases hemoglobin naturally', icon: '🫐' },
];
