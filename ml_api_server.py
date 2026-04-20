"""
HemaPulse AI - ML Prediction API Server
Serves ML model predictions via REST API for the web application
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import numpy as np
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for React app

# Load ML Models
MODEL_DIR = "ml_training"
HB_MODEL_PATH = os.path.join(MODEL_DIR, "hemoglobin_model.pkl")
CLASSIFIER_MODEL_PATH = os.path.join(MODEL_DIR, "anemia_5types_model.pkl")
CLASSIFIER_METADATA_PATH = os.path.join(MODEL_DIR, "anemia_5types_metadata.pkl")

print("Loading ML Models...")
try:
    hb_model = joblib.load(HB_MODEL_PATH)
    print("✓ Hemoglobin model loaded")
except Exception as e:
    print(f"✗ Failed to load Hemoglobin model: {e}")
    hb_model = None

try:
    classifier_model = joblib.load(CLASSIFIER_MODEL_PATH)
    classifier_metadata = joblib.load(CLASSIFIER_METADATA_PATH)
    anemia_types = classifier_metadata['classes']
    print(f"✓ Classifier loaded (Accuracy: {classifier_metadata['accuracy']:.1%})")
except Exception as e:
    print(f"✗ Failed to load Classifier: {e}")
    classifier_model = None
    anemia_types = {}

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'models': {
            'hemoglobin': hb_model is not None,
            'classifier': classifier_model is not None
        }
    })

@app.route('/predict/hemoglobin', methods=['POST'])
def predict_hemoglobin():
    """
    Predict hemoglobin level from PPG data
    
    Request body:
    {
        "red": 115000,
        "ir": 105000,
        "age": 25,
        "gender": 1,  // 1=Male, 0=Female
        "spo2": 98    // optional, will be derived if not provided
    }
    """
    try:
        data = request.json
        
        if not hb_model:
            return jsonify({'error': 'Hemoglobin model not loaded'}), 500
        
        # Extract features
        red = float(data.get('red', 0))
        ir = float(data.get('ir', 0))
        age = int(data.get('age', 25))
        gender = int(data.get('gender', 1))
        
        if red <= 0 or ir <= 0:
            return jsonify({'error': 'Invalid Red/IR values'}), 400
        
        # Calculate derived features (matching v3 training)
        ratio_red_ir = red / ir
        perfusion_index = (ir / red) * 100.0
        spo2_derived = np.clip(110 - 25 * ratio_red_ir, 85, 100)
        log_red = np.log1p(red)
        log_ir = np.log1p(ir)
        red_ir_product = red * ir
        red_ir_diff = red - ir
        age_red = age * red / 100000
        age_ir = age * ir / 100000
        gender_red = gender * red / 100000
        age_spo2 = age * spo2_derived
        
        # Create feature array (15 features)
        features = np.array([[
            red, ir, ratio_red_ir, perfusion_index,
            spo2_derived, log_red, log_ir,
            red_ir_product, red_ir_diff,
            age, gender,
            age_red, age_ir, gender_red, age_spo2
        ]])
        
        # Predict
        predicted_hb = float(hb_model.predict(features)[0])
        
        return jsonify({
            'hemoglobin': round(predicted_hb, 2),
            'unit': 'g/dL',
            'features_used': {
                'red': red,
                'ir': ir,
                'ratio': round(ratio_red_ir, 3),
                'perfusion_index': round(perfusion_index, 2),
                'spo2_derived': round(spo2_derived, 1)
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/predict/anemia', methods=['POST'])
def predict_anemia():
    """
    Classify anemia type
    
    Request body:
    {
        "spo2": 95,
        "heartRate": 75,
        "hemoglobin": 9.5,
        "activity": 1.5,
        "gender": 1,
        "age": 25
    }
    """
    try:
        data = request.json
        
        if not classifier_model:
            return jsonify({'error': 'Classifier model not loaded'}), 500
        
        # Extract features
        spo2 = float(data.get('spo2', 95))
        hr = float(data.get('heartRate', 75))
        hb = float(data.get('hemoglobin', 12))
        activity = float(data.get('activity', 1.5))
        gender = int(data.get('gender', 1))
        age = int(data.get('age', 25))
        
        # Check if healthy
        if hb >= 12.0:
            return jsonify({
                'anemia_type': 'Healthy / Normal',
                'anemia_type_id': 0,
                'confidence': 100.0,
                'hemoglobin': hb,
                'recommendation': 'Hemoglobin levels are within normal range.'
            })
        
        # Calculate derived features (matching v3 training)
        hr_spo2_ratio = hr / spo2
        hb_activity = hb * activity
        fatigue_index = (1.0 / max(activity, 0.1)) * (100 - spo2)
        cardiac_stress = hr / max(hb, 1.0)
        
        # Create feature array (10 features)
        features = np.array([[
            spo2, hr, hb, activity,
            gender, age,
            hr_spo2_ratio, hb_activity, fatigue_index, cardiac_stress
        ]])
        
        # Predict
        anemia_type_id = int(classifier_model.predict(features)[0])
        anemia_type_name = anemia_types.get(anemia_type_id, "Unknown")
        
        # Get probability if available
        confidence = 95.0  # Default
        if hasattr(classifier_model, 'predict_proba'):
            proba = classifier_model.predict_proba(features)[0]
            confidence = float(max(proba) * 100)
        
        # Generate recommendation
        recommendations = {
            1: 'Iron Deficiency detected. Increase iron-rich foods (red meat, spinach, lentils). Consider iron supplements.',
            2: 'B12/Folate Deficiency detected. Increase B12 sources (eggs, dairy, fortified cereals). Consider B12 supplements.',
            3: 'Hemolytic Anemia detected. Consult a hematologist immediately for specialized treatment.',
            4: 'Aplastic Anemia detected. Urgent medical attention required. Contact your healthcare provider.',
            5: 'Chronic Disease Anemia detected. Focus on managing underlying condition. Consult your doctor.'
        }
        
        return jsonify({
            'anemia_type': anemia_type_name,
            'anemia_type_id': anemia_type_id,
            'confidence': round(confidence, 1),
            'hemoglobin': hb,
            'recommendation': recommendations.get(anemia_type_id, 'Consult healthcare provider.'),
            'features_used': {
                'spo2': spo2,
                'heart_rate': hr,
                'activity': activity,
                'fatigue_index': round(fatigue_index, 2),
                'cardiac_stress': round(cardiac_stress, 2)
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/predict/full', methods=['POST'])
def predict_full():
    """
    Full prediction pipeline: Hemoglobin + Anemia Type
    
    Request body:
    {
        "red": 115000,
        "ir": 105000,
        "spo2": 95,
        "heartRate": 75,
        "activity": 1.5,
        "age": 25,
        "gender": 1
    }
    """
    try:
        data = request.json
        
        # Step 1: Predict Hemoglobin
        hb_response = predict_hemoglobin()
        if hb_response[1] != 200:
            return hb_response
        
        hb_data = hb_response[0].get_json()
        predicted_hb = hb_data['hemoglobin']
        
        # Step 2: Predict Anemia Type
        anemia_data = {
            'spo2': data.get('spo2', 95),
            'heartRate': data.get('heartRate', 75),
            'hemoglobin': predicted_hb,
            'activity': data.get('activity', 1.5),
            'gender': data.get('gender', 1),
            'age': data.get('age', 25)
        }
        
        anemia_response = predict_anemia()
        if anemia_response[1] != 200:
            return anemia_response
        
        anemia_result = anemia_response[0].get_json()
        
        # Combine results
        return jsonify({
            'hemoglobin': hb_data,
            'anemia': anemia_result,
            'timestamp': data.get('timestamp', None)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/models/info', methods=['GET'])
def models_info():
    """Get information about loaded models"""
    info = {
        'hemoglobin_model': {
            'loaded': hb_model is not None,
            'type': 'Regression',
            'features': 15,
            'output': 'Hemoglobin (g/dL)'
        },
        'classifier_model': {
            'loaded': classifier_model is not None,
            'type': 'Classification',
            'features': 10,
            'classes': len(anemia_types) if anemia_types else 0,
            'anemia_types': anemia_types if anemia_types else {}
        }
    }
    
    if classifier_metadata:
        info['classifier_model']['accuracy'] = classifier_metadata.get('accuracy', 0)
        info['classifier_model']['version'] = classifier_metadata.get('version', 'unknown')
    
    return jsonify(info)

if __name__ == '__main__':
    print("\n" + "="*60)
    print("HemaPulse AI - ML Prediction API Server")
    print("="*60)
    print("\nEndpoints:")
    print("  GET  /health              - Health check")
    print("  POST /predict/hemoglobin  - Predict hemoglobin")
    print("  POST /predict/anemia      - Classify anemia type")
    print("  POST /predict/full        - Full prediction pipeline")
    print("  GET  /models/info         - Model information")
    print("\nStarting server on http://localhost:5000")
    print("="*60 + "\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
