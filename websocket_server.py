"""
WebSocket Server for Real-Time Data Streaming
Bridges BLE data to web application via WebSocket
"""

import asyncio
import json
import joblib
import numpy as np
from datetime import datetime
from bleak import BleakClient, BleakScanner
import websockets
import os
from severity_classifier import classify_anemia_severity, suggest_possible_causes

# -------------------------------------------------------------------------
# CONFIGURATION
# -------------------------------------------------------------------------
DEVICE_NAME = "ESP32-HEALTH"
CHARACTERISTIC_UUID = "abcd1234-5678-1234-5678-abcdef123456"
WEBSOCKET_PORT = 8765

# Load ML Models
MODEL_DIR = "ml_training"
HB_MODEL_PATH = os.path.join(MODEL_DIR, "hemoglobin_model.pkl")

print("="*70)
print("VitalSense AI - Real-Time WebSocket Server")
print("="*70)
print()

# Load ML Models
print("Loading ML Models...")
try:
    hb_model = joblib.load(HB_MODEL_PATH)
    
    # Try to load RF model for ensemble
    rf_model_path = os.path.join(MODEL_DIR, "hemoglobin_rf_model.pkl")
    if os.path.exists(rf_model_path):
        hb_rf_model = joblib.load(rf_model_path)
        print("✓ Ensemble models loaded (GB + RF)")
    else:
        hb_rf_model = None
        print("✓ Hemoglobin model loaded")
    
    # Load metadata to show model info
    metadata_path = os.path.join(MODEL_DIR, "hemoglobin_metadata.pkl")
    if os.path.exists(metadata_path):
        metadata = joblib.load(metadata_path)
        print(f"  Model: {metadata.get('model_type', 'Unknown')}")
        print(f"  Accuracy: ±{metadata.get('test_mae', 0):.3f} g/dL")
        print(f"  Trained on: {metadata.get('n_train_samples', 0):,} samples")
        if hb_rf_model:
            print(f"  GB weight: {metadata.get('w_gb', 0.5):.2f}, RF weight: {metadata.get('w_rf', 0.5):.2f}")
        print(f"  Works for all users - no calibration needed!")
except Exception as e:
    print(f"✗ Failed to load Hemoglobin model: {e}")
    hb_model = None
    hb_rf_model = None

print("✓ Severity classifier loaded (WHO-based)")
print()

# Store connected WebSocket clients
connected_clients = set()

# Current user profile (set by web app)
current_user_profile = {
    'age': 25,
    'gender': 'M',
    'weight': 70,
    'height': 170
}

# Latest data for new connections
latest_data = {
    'type': 'sensor_data',
    'timestamp': None,
    'connected': False,
    'data': {}
}

async def broadcast_data(data):
    """Send data to all connected WebSocket clients"""
    if connected_clients:
        message = json.dumps(data)
        # Send to all clients, remove disconnected ones
        disconnected = set()
        for client in connected_clients:
            try:
                await client.send(message)
            except websockets.exceptions.ConnectionClosed:
                disconnected.add(client)
        
        # Remove disconnected clients
        connected_clients.difference_update(disconnected)

async def notification_handler(sender, data):
    """Handle incoming BLE data and broadcast to WebSocket clients"""
    global latest_data
    
    try:
        payload = data.decode('utf-8').strip()
        print(f"[BLE] {payload}")
        
        # Parse: HR,SpO2,Temp,AccX,AccY,AccZ,Red,IR
        values = [x.strip() for x in payload.split(',')]
        
        if len(values) >= 8:
            hr = float(values[0])
            spo2 = float(values[1])
            temp = float(values[2])
            ax = float(values[3])
            ay = float(values[4])
            az = float(values[5])
            raw_red = float(values[6])
            raw_ir = float(values[7])
            
            # Calculate activity level
            activity_magnitude = np.sqrt(ax**2 + ay**2 + az**2)
            
            # Get user characteristics
            user_age = current_user_profile.get('age', 25)
            user_gender = 1 if current_user_profile.get('gender', 'M') == 'M' else 0
            user_weight = current_user_profile.get('weight', 70)
            user_height = current_user_profile.get('height', 170)
            
            # Calculate derived user characteristics
            user_bmi = user_weight / ((user_height / 100) ** 2)
            user_bsa = np.sqrt((user_height * user_weight) / 3600)
            
            # Normalize user characteristics
            age_normalized = (user_age - 18) / (80 - 18)
            weight_normalized = (user_weight - 45) / (120 - 45)
            height_normalized = (user_height - 145) / (200 - 145)
            
            # BMI category: 0=underweight, 1=normal, 2=overweight, 3=obese
            if user_bmi < 18.5:
                bmi_category = 0
            elif user_bmi < 25:
                bmi_category = 1
            elif user_bmi < 30:
                bmi_category = 2
            else:
                bmi_category = 3
            
            # Predict Hemoglobin
            predicted_hb = 0.0
            if hb_model and raw_red > 0 and raw_ir > 0:
                try:
                    # PPG features
                    ratio_red_ir = raw_red / raw_ir
                    perfusion_index = (raw_ir / raw_red) * 100.0
                    spo2_derived = np.clip(110 - 25 * ratio_red_ir, 85, 100)
                    log_red = np.log1p(raw_red)
                    log_ir = np.log1p(raw_ir)
                    red_ir_product = raw_red * raw_ir
                    red_ir_diff = raw_red - raw_ir
                    red_ir_sum = raw_red + raw_ir
                    
                    # Interaction features
                    age_red = user_age * raw_red / 100000
                    age_ir = user_age * raw_ir / 100000
                    age_ratio = user_age * ratio_red_ir
                    age_spo2 = user_age * spo2
                    
                    gender_red = user_gender * raw_red / 100000
                    gender_ir = user_gender * raw_ir / 100000
                    gender_ratio = user_gender * ratio_red_ir
                    
                    bmi_red = user_bmi * raw_red / 100000
                    bmi_ir = user_bmi * raw_ir / 100000
                    bmi_spo2 = user_bmi * spo2
                    
                    weight_red = user_weight * raw_red / 100000
                    weight_hr = user_weight * hr / 100
                    
                    hr_spo2 = hr * spo2 / 100
                    temp_hr = temp * hr / 100
                    
                    bsa_red = user_bsa * raw_red / 100000
                    
                    # Create feature array (must match training order)
                    features = np.array([[
                        raw_red, raw_ir, hr, spo2, temp,
                        ratio_red_ir, perfusion_index, spo2_derived,
                        log_red, log_ir,
                        red_ir_product, red_ir_diff, red_ir_sum,
                        user_age, user_gender, user_weight, user_height, user_bmi,
                        age_normalized, weight_normalized, height_normalized, bmi_category,
                        user_bsa,
                        age_red, age_ir, age_ratio, age_spo2,
                        gender_red, gender_ir, gender_ratio,
                        bmi_red, bmi_ir, bmi_spo2,
                        weight_red, weight_hr,
                        hr_spo2, temp_hr,
                        bsa_red,
                        # Extra features for improved model
                        hr * spo2 / (raw_red / 1000),   # pulse_pressure proxy
                        (raw_red + raw_ir) / 2,          # signal_strength
                        (raw_red - raw_ir) / (raw_red + raw_ir)  # ac_dc_ratio
                    ]])
                    
                    # Ensemble prediction (GB + RF weighted average)
                    gb_pred = float(hb_model.predict(features)[0])
                    if hb_rf_model:
                        rf_pred = float(hb_rf_model.predict(features)[0])
                        # Load weights from metadata
                        try:
                            w_gb = metadata.get('w_gb', 0.5)
                            w_rf = metadata.get('w_rf', 0.5)
                        except:
                            w_gb, w_rf = 0.5, 0.5
                        predicted_hb = gb_pred * w_gb + rf_pred * w_rf
                    else:
                        predicted_hb = gb_pred
                    predicted_hb = float(predicted_hb)
                    print(f"  [ML] Hb: {predicted_hb:.2f} g/dL (Age:{user_age}, Gender:{'M' if user_gender==1 else 'F'}, BMI:{user_bmi:.1f})")
                except Exception as e:
                    print(f"  [ML] Error: {e}")
                    import traceback
                    traceback.print_exc()
            
            # Classify Anemia Severity (WHO-based)
            severity_info = classify_anemia_severity(predicted_hb, user_gender)
            
            print(f"  [SEVERITY] {severity_info['severity']} - {severity_info['description']}")
            
            # Get possible causes if anemia detected
            possible_causes = []
            if severity_info['level'] > 0:  # Anemia detected
                possible_causes = suggest_possible_causes(predicted_hb)
            
            # Prepare data for WebSocket broadcast
            websocket_data = {
                'type': 'sensor_data',
                'timestamp': datetime.now().isoformat(),
                'connected': True,
                'data': {
                    'heartRate': round(hr, 1),
                    'spO2': round(spo2, 1),
                    'temperature': round(temp, 1),
                    'motion': {
                        'x': round(ax, 2),
                        'y': round(ay, 2),
                        'z': round(az, 2),
                        'detected': bool(activity_magnitude > 1.2)
                    },
                    'redIntensity': int(raw_red),
                    'irIntensity': int(raw_ir),
                    'perfusionIndex': round((raw_ir / raw_red) * 100, 2) if raw_red > 0 else 0,
                    'ratioRedIr': round(raw_red / raw_ir, 3) if raw_ir > 0 else 0,
                    'hemoglobin': round(predicted_hb, 2),
                    'severity': severity_info['severity'],
                    'severityLevel': severity_info['level'],
                    'severityDescription': severity_info['description'],
                    'recommendedAction': severity_info['action'],
                    'severityColor': severity_info['color'],
                    'urgency': severity_info['urgency'],
                    'possibleCauses': possible_causes
                }
            }
            
            # Update latest data
            latest_data = websocket_data
            
            # Broadcast to all connected clients
            await broadcast_data(websocket_data)
            
            print(f"  [WS] Broadcasted to {len(connected_clients)} client(s)")
            
    except Exception as e:
        print(f"✗ Error: {e}")

async def websocket_handler(websocket):
    """Handle WebSocket connections"""
    global current_user_profile
    
    client_id = f"{websocket.remote_address[0]}:{websocket.remote_address[1]}"
    print(f"[WS] Client connected: {client_id}")
    connected_clients.add(websocket)
    
    try:
        # Send latest data to new client
        if latest_data['timestamp']:
            await websocket.send(json.dumps(latest_data))
        
        # Keep connection alive and handle incoming messages
        async for message in websocket:
            try:
                data = json.loads(message)
                
                # Handle different message types
                if data.get('type') == 'ping':
                    await websocket.send(json.dumps({'type': 'pong'}))
                elif data.get('type') == 'get_status':
                    status = {
                        'type': 'status',
                        'connected': latest_data['connected'],
                        'clients': len(connected_clients),
                        'timestamp': datetime.now().isoformat()
                    }
                    await websocket.send(json.dumps(status))
                elif data.get('type') == 'update_user_profile':
                    # Update user profile
                    profile = data.get('profile', {})
                    current_user_profile['age'] = profile.get('age', 25)
                    current_user_profile['gender'] = profile.get('gender', 'M')
                    current_user_profile['weight'] = profile.get('weight', 70)
                    current_user_profile['height'] = profile.get('height', 170)
                    
                    print(f"[WS] Updated user profile: Age={current_user_profile['age']}, "
                          f"Gender={current_user_profile['gender']}, "
                          f"Weight={current_user_profile['weight']}kg, "
                          f"Height={current_user_profile['height']}cm")
                    
                    # Send confirmation
                    await websocket.send(json.dumps({
                        'type': 'profile_updated',
                        'profile': current_user_profile
                    }))
                    
            except json.JSONDecodeError:
                print(f"[WS] Invalid JSON from {client_id}")
                
    except websockets.exceptions.ConnectionClosed:
        pass
    finally:
        connected_clients.remove(websocket)
        print(f"[WS] Client disconnected: {client_id}")

async def ble_task():
    """BLE connection task"""
    print(f"[BLE] Scanning for '{DEVICE_NAME}'...")
    devices = await BleakScanner.discover(timeout=20.0)
    
    found_target = None
    for d in devices:
        if (d.name or "") == DEVICE_NAME:
            found_target = d
            break
    
    if not found_target:
        print(f"[BLE] ✗ Device '{DEVICE_NAME}' not found")
        return
    
    print(f"[BLE] ✓ Found {found_target.address}")
    print(f"[BLE] Connecting...")
    
    async with BleakClient(found_target, timeout=15.0) as client:
        print(f"[BLE] ✓ Connected")
        await client.start_notify(CHARACTERISTIC_UUID, notification_handler)
        
        # Keep connection alive
        while True:
            await asyncio.sleep(1)

async def main():
    """Main entry point"""
    print(f"[WS] Starting WebSocket server on port {WEBSOCKET_PORT}...")
    
    # Start WebSocket server
    ws_server = await websockets.serve(websocket_handler, "0.0.0.0", WEBSOCKET_PORT)
    print(f"[WS] ✓ WebSocket server running on ws://localhost:{WEBSOCKET_PORT}")
    print()
    print("="*70)
    print(f"User Profile System: Ready")
    print(f"Default Profile: Age={current_user_profile['age']}, Gender={current_user_profile['gender']}, "
          f"Weight={current_user_profile['weight']}kg, Height={current_user_profile['height']}cm")
    print("="*70)
    print()
    print("Web App Connection:")
    print(f"  ws://localhost:{WEBSOCKET_PORT}")
    print()
    print("Waiting for ESP32 and web clients...")
    print("Users can set their profile in the web app for personalized predictions")
    print("="*70)
    print("="*70)
    print()
    
    # Start BLE task
    ble_task_handle = asyncio.create_task(ble_task())
    
    # Keep server running
    await asyncio.gather(
        ws_server.wait_closed(),
        ble_task_handle
    )

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n✓ Server stopped")
        print("="*70)
