// ─────────────────────────────────────────────────────────────
//  Blynk HTTP API Integration
//  Reads sensor data from Blynk Cloud via REST API
// ─────────────────────────────────────────────────────────────

const BLYNK_AUTH_TOKEN = '6dpM8-9dmkthwe8UrpszOVSUjPcxK8E7';
const BLYNK_BASE_URL = 'https://blynk.cloud/external/api';

// Virtual Pin Mapping (must match ble_blynk_bridge.py)
const PIN_MAP = {
    heartRate: 'v0',
    spo2: 'v1',
    temperature: 'v2',
    accelX: 'v3',
    accelY: 'v4',
    accelZ: 'v5',
    hemoglobin: 'v6',
    anemiaType: 'v7',
};

export const ANEMIA_TYPES = {
    0: { name: 'Healthy / Normal', color: '#10B981', icon: '✅', desc: 'Hemoglobin levels are within normal range.' },
    1: { name: 'Iron Deficiency', color: '#ff9100', icon: '🔴', desc: 'Microcytic anemia — low iron reduces hemoglobin production' },
    2: { name: 'B12/Folate Deficiency', color: '#ffea00', icon: '🟡', desc: 'Macrocytic anemia — impaired DNA synthesis in red blood cells' },
    3: { name: 'Hemolytic', color: '#ea80fc', icon: '🟣', desc: 'Red blood cells destroyed faster than they are produced' },
    4: { name: 'Aplastic', color: '#ff1744', icon: '🔵', desc: 'Bone marrow fails to produce enough blood cells' },
    5: { name: 'Chronic Disease', color: '#448aff', icon: '⚪', desc: 'Anemia associated with chronic inflammation or illness' },
};

/**
 * Fetch a single virtual pin value from Blynk
 */
async function getPin(pin) {
    try {
        const res = await fetch(
            `${BLYNK_BASE_URL}/get?token=${BLYNK_AUTH_TOKEN}&${pin}`
        );
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        return Array.isArray(data) ? parseFloat(data[0]) : parseFloat(data);
    } catch (err) {
        console.warn(`[BlynkAPI] Failed to read ${pin}:`, err.message);
        return null;
    }
}

/**
 * Fetch all sensor data from Blynk in one batch
 * Returns: { heartRate, spo2, temperature, accelX, accelY, accelZ, timestamp, online }
 */
export async function fetchAllSensorData() {
    const results = {};
    const keys = Object.keys(PIN_MAP);

    const values = await Promise.all(
        keys.map((key) => getPin(PIN_MAP[key]))
    );

    keys.forEach((key, i) => {
        results[key] = values[i];
    });

    results.timestamp = Date.now();
    results.online = values.some((v) => v !== null);

    return results;
}

/**
 * Check if the Blynk device is online
 */
export async function isDeviceOnline() {
    try {
        const res = await fetch(
            `${BLYNK_BASE_URL}/isHardwareConnected?token=${BLYNK_AUTH_TOKEN}`
        );
        if (!res.ok) return false;
        const data = await res.json();
        return data === true;
    } catch {
        return false;
    }
}

/**
 * Generate simulated data for demo / offline mode
 */
export function generateDemoData() {
    const anemiaTypeId = Math.ceil(Math.random() * 5);
    return {
        heartRate: 68 + Math.random() * 20,
        spo2: 94 + Math.random() * 5,
        temperature: 36.2 + Math.random() * 1.5, // Celsius to match sensor raw
        accelX: -2000 + Math.random() * 4000,
        accelY: -2000 + Math.random() * 4000,
        accelZ: 14000 + Math.random() * 4000,
        hemoglobin: 10.5 + Math.random() * 5,
        anemiaType: anemiaTypeId,
        timestamp: Date.now(),
        online: false,
        demo: true,
    };
}

/**
 * Update user profile on Blynk for the python bridge to consume
 */
export async function updateUserProfile(age, gender) {
    try {
        // v8 = Age, v9 = Gender (1=Male, 0=Female)
        const genderVal = gender === 'Male' ? 1 : 0;
        await fetch(`${BLYNK_BASE_URL}/update?token=${BLYNK_AUTH_TOKEN}&v8=${age}&v9=${genderVal}`);
    } catch (e) {
        console.error("Failed to sync profile to Blynk", e);
    }
}
