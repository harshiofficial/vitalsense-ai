#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include "MAX30100_PulseOximeter.h"
#include "DHT.h"
#include <MPU6050.h>
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
#include <BLE2902.h>

// OLED
#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define OLED_RESET -1
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET);

// DHT11
#define DHTPIN 15
#define DHTTYPE DHT11
DHT dht(DHTPIN, DHTTYPE);

// MAX30100
PulseOximeter pox;

// MPU6050
MPU6050 mpu;
int16_t ax, ay, az;

// BLE
#define SERVICE_UUID        "12345678-1234-1234-1234-1234567890ab"
#define CHARACTERISTIC_UUID "abcd1234-5678-1234-5678-abcdef123456"
BLECharacteristic *pCharacteristic;
bool deviceConnected = false;

// Sensor data
float hr = 0;
float spo2 = 0;
float temp = 0;

// Timing
uint32_t tsLastReport = 0;
uint32_t tsLastDisplay = 0;
uint32_t tsLastBLE = 0;

class MyServerCallbacks: public BLEServerCallbacks {
  void onConnect(BLEServer* pServer) {
    deviceConnected = true;
    Serial.println("[BLE] CONNECTED");
  }
  void onDisconnect(BLEServer* pServer) {
    deviceConnected = false;
    Serial.println("[BLE] DISCONNECTED");
    pServer->startAdvertising();
  }
};

void onBeatDetected() {
  Serial.println("♥ Beat!");
}

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n\n╔═══════════════════════════════════════════╗");
  Serial.println("║   HEALTH MONITOR - FULL SETUP             ║");
  Serial.println("╚═══════════════════════════════════════════╝\n");

  // Initialize I2C
  Serial.println("[1/8] Initializing I2C...");
  Wire.begin(21, 22);
  delay(100);
  Serial.println("      ✓ I2C ready\n");

  // Initialize OLED
  Serial.println("[2/8] Initializing OLED...");
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(WHITE);
  display.println("Initializing...");
  display.display();
  Serial.println("      ✓ OLED ready\n");

  // Initialize DHT11
  Serial.println("[3/8] Initializing DHT11...");
  dht.begin();
  Serial.println("      ✓ DHT11 ready\n");

  // Initialize MPU6050
  Serial.println("[4/8] Initializing MPU6050...");
  mpu.initialize();
  if(mpu.testConnection()) {
    Serial.println("      ✓ MPU6050 connected\n");
  } else {
    Serial.println("      ⚠ MPU6050 not responding\n");
  }

  // Initialize MAX30100 FIRST (before BLE)
  Serial.println("[5/8] Initializing MAX30100...");
  if (!pox.begin()) {
    Serial.println("      ✗ MAX30100 FAILED");
    display.clearDisplay();
    display.setCursor(0, 0);
    display.println("MAX30100 FAILED");
    display.display();
    while(1) delay(1000);
  }
  pox.setIRLedCurrent(MAX30100_LED_CURR_50MA);
  pox.setOnBeatDetectedCallback(onBeatDetected);
  Serial.println("      ✓ MAX30100 ready\n");

  // Initialize BLE with minimal settings
  Serial.println("[6/8] Initializing BLE...");
  esp_ble_tx_power_set(ESP_BLE_PWR_TYPE_DEFAULT, ESP_PWR_LVL_P7);
  esp_ble_tx_power_set(ESP_BLE_PWR_TYPE_ADV, ESP_PWR_LVL_P7);
  
  BLEDevice::init("ESP32-HEALTH");
  BLEDevice::setMTU(23);
  
  BLEServer *pServer = BLEDevice::createServer();
  pServer->setCallbacks(new MyServerCallbacks());
  
  BLEService *pService = pServer->createService(SERVICE_UUID);
  pCharacteristic = pService->createCharacteristic(
    CHARACTERISTIC_UUID,
    BLECharacteristic::PROPERTY_NOTIFY
  );
  pCharacteristic->addDescriptor(new BLE2902());
  pService->start();
  
  BLEAdvertising *pAdvertising = BLEDevice::getAdvertising();
  pAdvertising->addServiceUUID(SERVICE_UUID);
  pAdvertising->setScanResponse(false);
  pAdvertising->setMinPreferred(0x06);
  pAdvertising->setMaxPreferred(0x12);
  pAdvertising->start();
  
  Serial.println("      ✓ BLE ready\n");

  // Re-stabilize MAX30100 after BLE
  Serial.println("[7/8] Re-stabilizing MAX30100...");
  delay(200);
  pox.shutdown();
  delay(100);
  pox.begin();
  Serial.println("      ✓ MAX30100 stable\n");

  Serial.println("[8/8] READY!\n");
  
  display.clearDisplay();
  display.setCursor(0, 0);
  display.println("READY!");
  display.println("Place finger...");
  display.display();

  tsLastReport = millis();
  tsLastDisplay = millis();
  tsLastBLE = millis();
}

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

    tsLastReport = currentTime;
  }

  // Update display every 500ms
  if (currentTime - tsLastDisplay > 500) {
    display.clearDisplay();
    display.setCursor(0, 0);

    if(hr > 40) {
      display.print("HR: ");
      display.println(hr);
      display.print("SpO2: ");
      display.println(spo2);
    } else {
      display.println("Place finger");
    }

    display.print("Temp: ");
    display.println(temp);
    display.print("AX: ");
    display.println(ax);
    
    display.print("BLE: ");
    if(deviceConnected) {
      display.println("ON");
    } else {
      display.println("OFF");
    }

    display.display();

    tsLastDisplay = currentTime;
  }

  // Serial output every 1 second
  if (currentTime - tsLastReport > 1000) {
    Serial.print("HR: "); Serial.print(hr);
    Serial.print(" SpO2: "); Serial.print(spo2);
    Serial.print(" Temp: "); Serial.print(temp);
    Serial.print(" AX: "); Serial.print(ax);
    Serial.print(" AY: "); Serial.print(ay);
    Serial.print(" AZ: "); Serial.println(az);
  }

  // Send BLE every 1 second
  if (currentTime - tsLastBLE > 1000) {
    if(deviceConnected) {
      String payload = String(hr, 1) + "," + String(spo2, 1) + "," +
                       String(temp, 1) + "," + String(ax) + "," +
                       String(ay) + "," + String(az);
      pCharacteristic->setValue(payload.c_str());
      pCharacteristic->notify();
      Serial.println("BLE: " + payload);
    }

    tsLastBLE = currentTime;
  }

  delay(1);
}
