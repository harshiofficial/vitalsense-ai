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
// RAW PPG VALUES (Red & IR from MAX30100)
// ─────────────────────────────────────────────────
// MAX30100 I2C address and FIFO register
#define MAX30100_I2C_ADDR 0x57
#define MAX30100_FIFO_DATA 0x05
#define MAX30100_FIFO_WR 0x02
#define MAX30100_FIFO_RD 0x04

uint16_t rawRed = 0, rawIR = 0;

// Read raw Red/IR values directly from MAX30100 FIFO via I2C
// This reads ONE sample from the FIFO without interfering with PulseOximeter
void readRawPPG() {
  // Check if FIFO has data (write pointer != read pointer)
  Wire.beginTransmission(MAX30100_I2C_ADDR);
  Wire.write(MAX30100_FIFO_WR);
  Wire.endTransmission(false);

  if (Wire.requestFrom((uint8_t)MAX30100_I2C_ADDR, (uint8_t)3) == 3) {
    uint8_t wrPtr = Wire.read();
    Wire.read(); // overflow counter (skip)
    uint8_t rdPtr = Wire.read();

    if (wrPtr != rdPtr) {
      // Data available — read one sample (4 bytes: IR_H, IR_L, Red_H, Red_L)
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
// SENSOR DATA
// ─────────────────────────────────────────────────
float hr = 0;
float spo2 = 0;
float temp = 0;

// Accelerometer in g-force (converted from raw)
float accelX = 0, accelY = 0, accelZ = 0;
const float MPU6050_SCALE = 16384.0; // ±2g sensitivity: 16384 LSB/g

// Timing
uint32_t tsLastReport = 0;
uint32_t tsLastDisplay = 0;
uint32_t tsLastBLE = 0;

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
  Serial.println("║   HEALTH MONITOR v2 — With Raw PPG       ║");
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
    while (1)
      delay(1000);
  }
  pox.setIRLedCurrent(MAX30100_LED_CURR_50MA);
  pox.setOnBeatDetectedCallback(onBeatDetected);
  Serial.println("      ✓ MAX30100 ready\n");

  // BLE — Increased MTU from 23 to 128 to prevent payload truncation
  Serial.println("[6/8] Initializing BLE...");
  esp_ble_tx_power_set(ESP_BLE_PWR_TYPE_DEFAULT, ESP_PWR_LVL_P7);
  esp_ble_tx_power_set(ESP_BLE_PWR_TYPE_ADV, ESP_PWR_LVL_P7);

  BLEDevice::init("ESP32-HEALTH");
  BLEDevice::setMTU(128); // ← FIXED: Was 23, caused payload truncation

  BLEServer *pServer = BLEDevice::createServer();
  pServer->setCallbacks(new MyServerCallbacks());

  BLEService *pService = pServer->createService(SERVICE_UUID);
  pCharacteristic = pService->createCharacteristic(
      CHARACTERISTIC_UUID, BLECharacteristic::PROPERTY_NOTIFY);
  pCharacteristic->addDescriptor(new BLE2902());
  pService->start();

  BLEAdvertising *pAdvertising = BLEDevice::getAdvertising();
  pAdvertising->addServiceUUID(SERVICE_UUID);
  pAdvertising->setScanResponse(false);
  pAdvertising->setMinPreferred(0x06);
  pAdvertising->setMaxPreferred(0x12);
  pAdvertising->start();

  Serial.println("      ✓ BLE ready (MTU=128)\n");

  // Re-stabilize MAX30100 after BLE
  Serial.println("[7/8] Re-stabilizing MAX30100...");
  delay(200);
  pox.shutdown();
  delay(100);
  pox.begin();
  Serial.println("      ✓ MAX30100 stable\n");

  Serial.println("[8/8] READY!\n");
  Serial.println("BLE Payload Format: HR,SpO2,Temp,AccX,AccY,AccZ,Red,IR\n");

  display.clearDisplay();
  display.setCursor(0, 0);
  display.println("READY v2!");
  display.println("Place finger...");
  display.display();

  tsLastReport = millis();
  tsLastDisplay = millis();
  tsLastBLE = millis();
}

// ─────────────────────────────────────────────────
// MAIN LOOP
// ─────────────────────────────────────────────────
void loop() {
  // CRITICAL: Update MAX30100 every iteration
  pox.update();

  uint32_t currentTime = millis();

  // Read sensors every 500ms
  if (currentTime - tsLastReport > 500) {
    hr = pox.getHeartRate();
    spo2 = pox.getSpO2();
    temp = dht.readTemperature();
    mpu.getAcceleration(&ax, &ay, &az);

    // Convert raw accelerometer to g-force
    accelX = ax / MPU6050_SCALE;
    accelY = ay / MPU6050_SCALE;
    accelZ = az / MPU6050_SCALE;

    // Read raw PPG values from MAX30100
    readRawPPG();

    tsLastReport = currentTime;
  }

  // Update display every 500ms
  if (currentTime - tsLastDisplay > 500) {
    display.clearDisplay();
    display.setCursor(0, 0);

    if (hr > 40) {
      display.print("HR: ");
      display.println(hr, 0);
      display.print("SpO2: ");
      display.print(spo2, 0);
      display.println("%");
    } else {
      display.println("Place finger");
    }

    display.print("Temp: ");
    display.print(temp, 1);
    display.println(" C");

    // Show raw PPG on OLED
    display.print("Red:");
    display.print(rawRed);
    display.print(" IR:");
    display.println(rawIR);

    display.print("BLE: ");
    display.println(deviceConnected ? "ON" : "OFF");

    display.display();
    tsLastDisplay = currentTime;
  }

  // Send BLE every 1 second
  // Format: HR,SpO2,Temp,AccX,AccY,AccZ,Red,IR (8 values)
  if (currentTime - tsLastBLE > 1000) {
    if (deviceConnected) {
      // Send accelerometer as g-force (float, 2 decimals)
      // Send Raw Red/IR as integers
      String payload = String(hr, 1) + "," + String(spo2, 1) + "," +
                       String(temp, 1) + "," + String(accelX, 2) + "," +
                       String(accelY, 2) + "," + String(accelZ, 2) + "," +
                       String(rawRed) + "," + String(rawIR);

      pCharacteristic->setValue(payload.c_str());
      pCharacteristic->notify();
      Serial.println("BLE: " + payload);
    }

    tsLastBLE = currentTime;
  }

  delay(1);
}
