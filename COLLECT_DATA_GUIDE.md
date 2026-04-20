# 📊 Training Data Collection Guide

## Why You Need This

Your system currently shows the same hemoglobin value (~14 g/dL) for everyone because the model was trained on generic data. To make it work for different people, you need to collect real sensor readings from people with known hemoglobin values.

---

## What You Need

### For Each Person:
1. ✅ **Lab test result** with actual hemoglobin value (from doctor/clinic)
2. ✅ **ESP32 sensor** (your current setup)
3. ✅ **2 minutes** of their time
4. ✅ **Their age and gender**

### Minimum Dataset:
- **3 people** with different Hb values
- Example:
  - Person 1: Hb = 10.8 g/dL (mild anemia)
  - Person 2: Hb = 14.2 g/dL (normal)
  - Person 3: Hb = 12.5 g/dL (borderline)

### Ideal Dataset:
- **5-10 people** with varied Hb values
- Mix of genders and ages
- Range from 8-16 g/dL

---

## Step-by-Step Process

### Step 1: Prepare

1. Make sure ESP32 is powered on and sensor is working
2. Open a terminal in your project folder
3. Have the person's lab results ready

### Step 2: Run Collection Script

```bash
python collect_training_data.py
```

### Step 3: Enter Information

The script will ask:

```
Actual Hemoglobin (g/dL) from lab test: 10.8
Age: 25
Gender (M/F): F
Name/ID (for tracking): User1
How many samples to collect? (recommended: 30): 30
```

**Important:** Use the ACTUAL hemoglobin value from their recent lab test!

### Step 4: Collect Samples

```
Please place finger on sensor and keep it steady!

[1/30] HR:72 SpO2:98% Red:45000 IR:42000
[2/30] HR:73 SpO2:98% Red:45100 IR:42100
...
[30/30] HR:72 SpO2:97% Red:45050 IR:42050

✓ Collected 30 samples!
```

**Tips:**
- Keep finger still during collection
- Takes about 30 seconds
- Make sure signal quality is good

### Step 5: Repeat for Each Person

Repeat Steps 2-4 for each person with a different hemoglobin value.

---

## After Collecting Data

### Check What You Have

```bash
# View collected data
type ml_training\collected_training_data.csv
```

You should see entries for each person.

### Retrain the Model

```bash
python retrain_model.py
```

**Expected Output:**
```
======================================================================
HemaPulse AI - Model Retraining
======================================================================

[1/6] Loading training data...
      ✓ Loaded 90 samples
      ✓ Unique users: 3
      ✓ Hb range: 10.8 - 14.2 g/dL

      User breakdown:
        • User1: 30 samples, Hb=10.8 g/dL
        • User2: 30 samples, Hb=14.2 g/dL
        • User3: 30 samples, Hb=12.5 g/dL

[2/6] Engineering features...
      ✓ Created 19 features

[3/6] Preparing training data...
      ✓ X shape: (90, 19)
      ✓ Train: 72 samples
      ✓ Test: 18 samples

[4/6] Training model...
      ✓ Model trained

[5/6] Evaluating model...

      Training Performance:
        MAE: 0.15 g/dL
        R²:  0.98

      Test Performance:
        MAE: 0.35 g/dL
        R²:  0.95

      Per-User Accuracy:
        • User1: Actual=10.8, Predicted=10.9, MAE=0.10
        • User2: Actual=14.2, Predicted=14.1, MAE=0.12
        • User3: Actual=12.5, Predicted=12.6, MAE=0.08

[6/6] Saving model...
      ✓ Backed up old model
      ✓ Saved model to: ml_training/hemoglobin_model.pkl
      ✓ Saved metadata

======================================================================
✓ MODEL RETRAINING COMPLETE!
======================================================================

Model Performance:
  • Test MAE: 0.35 g/dL
  • Test R²: 0.95
  • Trained on 90 samples from 3 users

Next Steps:
  1. Restart websocket_server.py to load new model
  2. Test with all users to verify accuracy
  3. Collect more data if accuracy is still low
```

### Restart the System

```bash
# Stop current WebSocket server (Ctrl+C)
# Then restart:
python websocket_server.py
```

### Test It!

Now test with each person:
- Person 1 should see ~10.8 g/dL ✓
- Person 2 should see ~14.2 g/dL ✓
- Person 3 should see ~12.5 g/dL ✓

---

## Troubleshooting

### "Device not found"
- Make sure ESP32 is powered on
- Check OLED shows "READY v3!"
- Try resetting ESP32

### "No valid readings"
- Place finger firmly on sensor
- Wait for signal quality > 30%
- Check Serial Monitor for errors

### "Not enough samples"
- Keep finger still
- Ensure good contact with sensor
- Try different finger

### Model accuracy still low
- Collect data from more people
- Ensure lab values are recent (within 1 month)
- Check sensor is working properly

---

## Quick Reference

### Collect Data
```bash
python collect_training_data.py
```

### Retrain Model
```bash
python retrain_model.py
```

### Start System
```bash
python websocket_server.py
```

### Check Files
```bash
# View collected data
type ml_training\collected_training_data.csv

# View individual user files
dir ml_training\user_data_*.csv
```

---

## Example Session

```bash
PS> python collect_training_data.py

======================================================================
HemaPulse AI - Training Data Collection
======================================================================

This tool collects sensor data from real users with known Hb values
to improve the model's accuracy across different people.

Please provide the following information:
----------------------------------------------------------------------
Actual Hemoglobin (g/dL) from lab test: 10.8
Age: 25
Gender (M/F): F
Name/ID (for tracking): Alice

How many samples to collect? (recommended: 30): 30

======================================================================
User: Alice
Actual Hb: 10.8 g/dL
Age: 25, Gender: F
Collecting 30 samples...
======================================================================

Please place finger on sensor and keep it steady!

[BLE] Scanning for device...
[BLE] ✓ Found D4:E9:F4:EE:7F:1E
[BLE] Connecting...

[BLE] ✓ Connected

[1/30] HR:72 SpO2:98% Red:45200 IR:41800
[2/30] HR:73 SpO2:98% Red:45150 IR:41850
[3/30] HR:72 SpO2:97% Red:45180 IR:41820
...
[30/30] HR:72 SpO2:98% Red:45190 IR:41830

✓ Collected 30 samples!

======================================================================
Saving Data
======================================================================

✓ Saved to: ml_training/user_data_Alice_20240211_153022.csv
✓ Appended to master file: ml_training/collected_training_data.csv
  Total samples in master: 30
  Unique users: 1

======================================================================
✓ DATA COLLECTION COMPLETE!
======================================================================

Collected 30 samples from Alice
Actual Hb: 10.8 g/dL

Next steps:
1. Collect data from more people with different Hb values
2. Run: python retrain_model.py
3. The model will learn from real user data!
======================================================================
```

---

## Tips for Best Results

### 1. Get Recent Lab Values
- Use lab results from within the last month
- Older values may not be accurate

### 2. Diverse Dataset
- Include people with different Hb values
- Mix of genders and ages
- Range from low (8-10) to normal (12-16)

### 3. Good Sensor Contact
- Clean sensor before each person
- Firm but gentle finger pressure
- Keep finger still during collection

### 4. Multiple Sessions
- Can collect data over multiple days
- Each person only needs 2 minutes
- Data accumulates in master file

### 5. Verify Quality
- Check signal quality on OLED
- Ensure HR and SpO2 are reasonable
- Discard bad readings

---

## Expected Timeline

- **Person 1:** 5 minutes (setup + collection)
- **Person 2:** 2 minutes (collection only)
- **Person 3:** 2 minutes (collection only)
- **Retraining:** 1 minute
- **Testing:** 5 minutes

**Total: ~15 minutes to fix the multi-user issue!**

---

## Success Criteria

After retraining, the model should:
- ✅ Predict within ±0.5 g/dL for each person
- ✅ Show different values for different people
- ✅ Have Test MAE < 0.5 g/dL
- ✅ Have Test R² > 0.90

If not meeting these criteria:
- Collect data from 2-3 more people
- Ensure lab values are accurate
- Check sensor is working properly

---

## Ready to Start?

1. Gather 3 people with recent lab results
2. Run `python collect_training_data.py` for each
3. Run `python retrain_model.py`
4. Restart system and test!

**Let's fix the multi-user issue! 🎯**

