/*
  [!] IMPORTANT [!] AVOID COMPILATION ERRORS:
  1. Go to Tools > Partition Scheme > "Huge APP (3MB No OTA/1MB SPIFFS)" (You
  did this, good!)
  2. Install "Blynk" library (Version 1.3.2) if not installed.
  3. Include headers in THIS EXACT ORDER to fix macro conflicts.
*/

#define BLYNK_PRINT Serial
#define BLYNK_USE_DIRECT_CONNECT

/*
   -------------------------------------------------------------------------
   BLYNK & BLE FIRST to avoid 'min/max' conflicts with other libraries
   -------------------------------------------------------------------------
*/
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BlynkSimpleEsp32_BLE.h>

/*
   -------------------------------------------------------------------------
   SENSOR LIBRARIES (Using quotes like your original code)
   -------------------------------------------------------------------------
*/
#include "DHT.h"
#include "MAX30100_PulseOximeter.h"
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <MPU6050.h>
#include <Wire.h>


// --------------------------------------------------------------------------
// BLYNK AUTH TOKEN
// --------------------------------------------------------------------------
char auth[] = "YOUR_BLYNK_AUTH_TOKEN"; // <--- PASTE YOUR TOKEN HERE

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

// Sensor data
float hr = 0;
float spo2 = 0;
float temp = 0;

// Timing
uint32_t tsLastReport = 0;
uint32_t tsLastDisplay = 0;
uint32_t tsLastBlynk = 0;

void onBeatDetected() { Serial.println("♥ Beat!"); }

void setup() {
  Serial.begin(115200);
  delay(1000); // Give time for Serial Monitor

  Serial.println("Starting...");

  // Initialize I2C
  Wire.begin(21, 22);

  // Initialize OLED
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) { // Check if OLED works
    Serial.println(F("SSD1306 allocation failed"));
    // Don't loop forever here, just continue without OLED
  } else {
    display.clearDisplay();
    display.setTextSize(1);
    display.setTextColor(WHITE);
    display.println("Initializing...");
    display.display();
  }

  // Initialize DHT11
  dht.begin();

  // Initialize MPU6050
  mpu.initialize();
  if (!mpu.testConnection()) {
    Serial.println("MPU6050 Error");
  }

  // Initialize MAX30100
  if (!pox.begin()) {
    Serial.println("MAX30100 FAILED");
    display.clearDisplay();
    display.setCursor(0, 0);
    display.println("MAX30100 FAILED");
    display.display();
    while (1)
      delay(1000); // Halt if primary sensor fails
  }
  pox.setIRLedCurrent(MAX30100_LED_CURR_50MA);
  pox.setOnBeatDetectedCallback(onBeatDetected);

  // Initialize Blynk BLE
  Serial.println("Starting Blynk BLE...");
  Blynk.setDeviceName("ESP32-HEALTH");
  Blynk.begin(auth);

  Serial.println("READY!");
  display.clearDisplay();
  display.setCursor(0, 0);
  display.println("READY! Open Blynk");
  display.println("Place finger...");
  display.display();
}

void loop() {
  // CRITICAL: Update MAX30100 every iteration
  pox.update();

  // Blynk run
  Blynk.run();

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
    if (hr > 40) {
      display.print("HR: ");
      display.println(hr);
      display.print("SpO2: ");
      display.println(spo2);
    } else {
      display.println("Place finger");
    }

    display.print("Temp: ");
    display.println(temp);

    display.print("Ble: ");
    if (Blynk.connected())
      display.println("Conn");
    else
      display.println("Wait");

    display.display();
    tsLastDisplay = currentTime;
  }

  // Send to Blynk every 1000ms
  if (currentTime - tsLastBlynk > 1000) {
    if (hr > 0 || temp > 0) {
      Blynk.virtualWrite(V1, hr);
      Blynk.virtualWrite(V2, spo2);
      Blynk.virtualWrite(V3, temp);
      Blynk.virtualWrite(V4, ax);
      Blynk.virtualWrite(V5, ay);
      Blynk.virtualWrite(V6, az);

      Serial.print("Sent -> HR:");
      Serial.println(hr);
    }
    tsLastBlynk = currentTime;
  }
}
