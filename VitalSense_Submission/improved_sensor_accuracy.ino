/**
 * VITALSENSE AI - IMPROVED SENSOR ACCURACY VERSION
 * 
 * Enhancements:
 * 1. Moving average filter for stable readings
 * 2. Outlier detection and rejection
 * 3. Signal quality assessment
 * 4. Adaptive LED current based on signal strength
 * 5. Motion artifact detection and compensation
 */

#include "DHT.h"
#include "MAX30100_PulseOximeter.h"
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <BLE2902.h>
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
#include <MPU6050.h>
#include <Wire.h>

// ─────────────────────────────────────────────────
// HARDWARE PINS & CONFIG
// ─────────────────────────────────────────────────
#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define OLED_RESET -1
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET);

#define DHTPIN 15
#define DHTTYPE DHT11
DHT dht(DHTPIN, DHTTYPE);

PulseOximeter pox;
MPU6050 mpu;
int16_t ax, ay, az;

// ─────────────────────────────────────────────────
// BLE CONFIG
// ─────────────────────────────────────────────────
#define SERVICE_UUID "12345678-1234-1234-1234-1234567890ab"
#define CHARACTERISTIC_UUID "abcd1234-5678-1234-5678-abcdef123456"
BLECharacteristic *pCharacteristic;
bool deviceConnected = false;

// ─────────────────────────────────────────────────
// SENSOR ACCURACY IMPROVEMENTS
// ─────────────────────────────────────────────────
// Moving Average Filter
#define FILTER_SIZE 5
float hrBuffer[FILTER_SIZE] = {0};
float spo2Buffer[FILTER_SIZE] = {0};
float tempBuffer[FILTER_SIZE] = {0};
int filterIndex = 0;

// Signal Quality Metrics
float signalQuality = 0.0;  // 0-100%
bool fingerDetected = false;
uint32_t fingerDetectedTime = 0;
#define STABILIZATION_TIME 3000  // 3 seconds

// Outlier Detection
#define HR_MIN 40
#define HR_MAX 200
#define SPO2_MIN 70
#define SPO2_MAX 100

// Motion Detection
float motionMagnitude = 0.0;
#define MOTION_THRESHOLD 0.3  // g-force threshold

// Adaptive LED Current
LEDCurrent currentLEDCurrent = MAX30100_LED_CURR_50MA;

// ─────────────────────────────────────────────────
// RAW PPG VALUES
// ─────────────────────────────────────────────────
#define MAX30100_I2C_ADDR 0x57
#define MAX30100_FIFO_DATA 0x05
#define MAX30100_FIFO_WR 0x02
#define MAX30100_FIFO_RD 0x04

uint16_t rawRed = 0, rawIR = 0;

void readRawPPG() {
  Wire.beginTransmission(MAX30100_I2C_ADDR);
  Wire.write(MAX30100_FIFO_WR);
  Wire.endTransmission(false);

  if (Wire.requestFrom((uint8_t)MAX30100_I2C_ADDR, (uint8_t)3) == 3) {
    uint8_t wrPtr = Wire.read();
    Wire.read();
    uint8_t rdPtr = Wire.read();

    if (wrPtr != rdPtr) {
      Wire.beginTransmission(MAX30100_I2C_ADDR);
      Wire.write(MAX30100_FIFO_DATA);
      Wire.endTransmission(false);

      if (Wire.requestFrom((uint8_t)MAX30100_I2C_ADDR, (uint8_t)4) == 4) {
        rawIR = ((uint16_t)Wire.read() << 8) | Wire.read();
        rawRed = ((uint16_t)Wire.read() << 8) | Wire.read();
      }
    }
  }
}

// ─────────────────────────────────────────────────
// MOVING AVERAGE FILTER
// ─────────────────────────────────────────────────
float applyMovingAverage(float newValue, float* buffer) {
  buffer[filterIndex] = newValue;
  float sum = 0;
  int validCount = 0;
  
  for (int i = 0; i < FILTER_SIZE; i++) {
    if (buffer[i] > 0) {  // Only count valid readings
      sum += buffer[i];
      validCount++;
    }
  }
  
  return validCount > 0 ? sum / validCount : newValue;
}

// ─────────────────────────────────────────────────
// OUTLIER DETECTION
// ─────────────────────────────────────────────────
bool isValidHeartRate(float hr) {
  return hr >= HR_MIN && hr <= HR_MAX;
}

bool isValidSpO2(float spo2) {
  return spo2 >= SPO2_MIN && spo2 <= SPO2_MAX;
}

// ─────────────────────────────────────────────────
// SIGNAL QUALITY ASSESSMENT
// ─────────────────────────────────────────────────
float assessSignalQuality() {
  float quality = 0.0;
  
  // Check PPG signal strength
  if (rawRed > 10000 && rawIR > 10000) {
    quality += 30.0;
  }
  
  // Check motion stability
  if (motionMagnitude < MOTION_THRESHOLD) {
    quality += 30.0;
  }
  
  // Check finger detection time
  if (fingerDetected && (millis() - fingerDetectedTime > STABILIZATION_TIME)) {
    quality += 40.0;
  }
  
  return quality;
}

// ─────────────────────────────────────────────────
// ADAPTIVE LED CURRENT
// ─────────────────────────────────────────────────
void adjustLEDCurrent() {
  // Adjust LED current based on signal strength
  if (rawRed < 10000 || rawIR < 10000) {
    // Signal too weak, increase current
    currentLEDCurrent = MAX30100_LED_CURR_50MA;
    pox.setIRLedCurrent(currentLEDCurrent);
    Serial.println("[LED] Increased to 50mA");
  } else if (rawRed > 100000 || rawIR > 100000) {
    // Signal too strong, decrease current
    currentLEDCurrent = MAX30100_LED_CURR_24MA;
    pox.setIRLedCurrent(currentLEDCurrent);
    Serial.println("[LED] Decreased to 24mA");
  }
}

// ─────────────────────────────────────────────────
// SENSOR DATA
// ─────────────────────────────────────────────────
float hr = 0;
float spo2 = 0;
float temp = 0;
float accelX = 0, accelY = 0, accelZ = 0;
const float MPU6050_SCALE = 16384.0;

// Filtered values
float hrFiltered = 0;
float spo2Filtered = 0;
float tempFiltered = 0;

// Timing
uint32_t tsLastReport = 0;
uint32_t tsLastDisplay = 0;
uint32_t tsLastBLE = 0;
uint32_t tsLastLEDAdjust = 0;

// ─────────────────────────────────────────────────
// BLE CALLBACKS
// ─────────────────────────────────────────────────
class MyServerCallbacks : public BLEServerCallbacks {
  void onConnect(BLEServer *pServer) {
    deviceConnected = true;
    Serial.println("[BLE] CONNECTED");
  }
  void onDisconnect(BLEServer *pServer) {
    deviceConnected = false;
    Serial.println("[BLE] DISCONNECTED");
    pServer->startAdvertising();
  }
};

void onBeatDetected() { Serial.println("♥ Beat!"); }

// ─────────────────────────────────────────────────
// SETUP
// ─────────────────────────────────────────────────
void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n╔═══════════════════════════════════════════╗");
  Serial.println("║   VITALSENSE AI — IMPROVED ACCURACY v3    ║");
  Serial.println("╚═══════════════════════════════════════════╝\n");

  // I2C
  Serial.println("[1/8] Initializing I2C...");
  Wire.begin(21, 22);
  delay(100);
  Serial.println("      ✓ I2C ready\n");

  // OLED
  Serial.println("[2/8] Initializing OLED...");
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(WHITE);
  display.println("VitalSense AI");
  display.println("Initializing...");
  display.display();
  Serial.println("      ✓ OLED ready\n");

  // DHT11
  Serial.println("[3/8] Initializing DHT11...");
  dht.begin();
  Serial.println("      ✓ DHT11 ready\n");

  // MPU6050
  Serial.println("[4/8] Initializing MPU6050...");
  mpu.initialize();
  if (mpu.testConnection()) {
    Serial.println("      ✓ MPU6050 connected\n");
  } else {
    Serial.println("      ⚠ MPU6050 not responding\n");
  }

  // MAX30100
  Serial.println("[5/8] Initializing MAX30100...");
  if (!pox.begin()) {
    Serial.println("      ✗ MAX30100 FAILED");
    display.clearDisplay();
    display.setCursor(0, 0);
    display.println("MAX30100 FAILED");
    display.display();
    while (1) delay(1000);
  }
  pox.setIRLedCurrent(currentLEDCurrent);
  pox.setOnBeatDetectedCallback(onBeatDetected);
  Serial.println("      ✓ MAX30100 ready\n");

  // BLE
  Serial.println("[6/8] Initializing BLE...");
  esp_ble_tx_power_set(ESP_BLE_PWR_TYPE_DEFAULT, ESP_PWR_LVL_P7);
  esp_ble_tx_power_set(ESP_BLE_PWR_TYPE_ADV, ESP_PWR_LVL_P7);

  BLEDevice::init("ESP32-HEALTH");
  BLEDevice::setMTU(128);

  BLEServer *pServer = BLEDevice::createServer();
  pServer->setCallbacks(new MyServerCallbacks());

  BLEService *pService = pServer->createService(SERVICE_UUID);
  pCharacteristic = pService->createCharacteristic(
      CHARACTERISTIC_UUID,
      BLECharacteristic::PROPERTY_NOTIFY);
  pCharacteristic->addDescriptor(new BLE2902());
  pService->start();

  BLEAdvertising *pAdvertising = BLEDevice::getAdvertising();
  pAdvertising->addServiceUUID(SERVICE_UUID);
  pAdvertising->setScanResponse(false);
  pAdvertising->setMinPreferred(0x06);
  pAdvertising->setMaxPreferred(0x12);
  pAdvertising->start();

  Serial.println("      ✓ BLE ready (MTU=128)\n");

  // Re-stabilize MAX30100
  Serial.println("[7/8] Re-stabilizing MAX30100...");
  delay(200);
  pox.shutdown();
  delay(100);
  pox.begin();
  Serial.println("      ✓ MAX30100 stable\n");

  Serial.println("[8/8] READY!\n");
  Serial.println("Features:");
  Serial.println("  • Moving average filter");
  Serial.println("  • Outlier detection");
  Serial.println("  • Signal quality assessment");
  Serial.println("  • Adaptive LED current");
  Serial.println("  • Motion artifact detection\n");

  display.clearDisplay();
  display.setCursor(0, 0);
  display.println("VITALSENSE AI");
  display.println("READY v3!");
  display.println("Improved Accuracy");
  display.println("Place finger...");
  display.display();

  tsLastReport = millis();
  tsLastDisplay = millis();
  tsLastBLE = millis();
  tsLastLEDAdjust = millis();
}

// ─────────────────────────────────────────────────
// MAIN LOOP
// ─────────────────────────────────────────────────
void loop() {
  pox.update();
  uint32_t currentTime = millis();

  // Read sensors every 500ms
  if (currentTime - tsLastReport > 500) {
    // Read raw values
    hr = pox.getHeartRate();
    spo2 = pox.getSpO2();
    temp = dht.readTemperature();
    mpu.getAcceleration(&ax, &ay, &az);

    // Convert accelerometer to g-force
    accelX = ax / MPU6050_SCALE;
    accelY = ay / MPU6050_SCALE;
    accelZ = az / MPU6050_SCALE;

    // Calculate motion magnitude
    motionMagnitude = sqrt(accelX*accelX + accelY*accelY + accelZ*accelZ) - 1.0;
    if (motionMagnitude < 0) motionMagnitude = 0;

    // Read raw PPG
    readRawPPG();

    // Detect finger presence
    if (rawRed > 10000 && rawIR > 10000) {
      if (!fingerDetected) {
        fingerDetected = true;
        fingerDetectedTime = currentTime;
        Serial.println("[FINGER] Detected");
      }
    } else {
      fingerDetected = false;
    }

    // Apply filters only to valid readings
    if (isValidHeartRate(hr) && hr > 0) {
      hrFiltered = applyMovingAverage(hr, hrBuffer);
    }
    if (isValidSpO2(spo2) && spo2 > 0) {
      spo2Filtered = applyMovingAverage(spo2, spo2Buffer);
    }
    if (temp > 0 && temp < 50) {
      tempFiltered = applyMovingAverage(temp, tempBuffer);
    }

    // Update filter index
    filterIndex = (filterIndex + 1) % FILTER_SIZE;

    // Assess signal quality
    signalQuality = assessSignalQuality();

    tsLastReport = currentTime;
  }

  // Adjust LED current every 5 seconds
  if (currentTime - tsLastLEDAdjust > 5000) {
    adjustLEDCurrent();
    tsLastLEDAdjust = currentTime;
  }

  // Update display every 500ms
  if (currentTime - tsLastDisplay > 500) {
    display.clearDisplay();
    display.setCursor(0, 0);

    if (fingerDetected && signalQuality > 50) {
      display.print("HR: ");
      display.println(hrFiltered, 0);
      display.print("SpO2: ");
      display.print(spo2Filtered, 0);
      display.println("%");
    } else {
      display.println("Place finger");
      display.print("Quality: ");
      display.print(signalQuality, 0);
      display.println("%");
    }

    display.print("Temp: ");
    display.print(tempFiltered, 1);
    display.println(" C");

    display.print("Motion: ");
    display.println(motionMagnitude < MOTION_THRESHOLD ? "OK" : "HIGH");

    display.print("BLE: ");
    display.println(deviceConnected ? "ON" : "OFF");

    display.display();
    tsLastDisplay = currentTime;
  }

  // Send BLE every 1 second (only send filtered, quality-checked data)
  if (currentTime - tsLastBLE > 1000) {
    if (deviceConnected && signalQuality > 30) {
      String payload = String(hrFiltered, 1) + "," + String(spo2Filtered, 1) + "," +
                       String(tempFiltered, 1) + "," + String(accelX, 2) + "," +
                       String(accelY, 2) + "," + String(accelZ, 2) + "," +
                       String(rawRed) + "," + String(rawIR);

      pCharacteristic->setValue(payload.c_str());
      pCharacteristic->notify();
      
      Serial.print("BLE: " + payload);
      Serial.print(" | Quality: ");
      Serial.print(signalQuality, 0);
      Serial.println("%");
    }

    tsLastBLE = currentTime;
  }

  delay(1);
}
