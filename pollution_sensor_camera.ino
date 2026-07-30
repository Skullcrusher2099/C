/*
 * ============================================================
 *  Car Pollution Testing System — ESP32-S3 CAM (Simple BLE)
 *  No camera used. No WiFi. Just sensors + Bluetooth BLE.
 * ============================================================
 *
 *  WIRING:
 *  ─────────────────────────────────────────────────────────
 *  MQ7    VCC → 5V       GND → GND     DO → GPIO 19
 *  MQ135  VCC → 5V       GND → GND     DO → GPIO 20
 *  TCRT   VCC → 3V3      GND → GND     DO → GPIO 42   AO → GPIO 41
 * ============================================================
 */

#include <Arduino.h>
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
#include <BLE2902.h>
#include <ArduinoJson.h>

// ── On ESP32-S3, USB CDC Serial = Serial (with USB Mode = Hardware CDC)
// ── We use a macro so it is easy to swap if needed
#define DBG Serial

// ── BLE UUIDs — must match Python exactly ────────────────────────────────
#define SERVICE_UUID        "4fafc201-1fb5-459e-8fcc-c5c9c331914b"
#define CHARACTERISTIC_UUID "beb5483e-36e1-4688-b7f5-ea07361b26a8"

// ── SENSOR PINS ───────────────────────────────────────────────────────────
#define MQ7_DO    19
#define MQ135_DO  20
#define TCRT_DO   42
#define TCRT_AO   41

// ── BLE globals ───────────────────────────────────────────────────────────
BLEServer*         pServer         = nullptr;
BLECharacteristic* pCharacteristic = nullptr;
bool               bleConnected    = false;

// ── State ─────────────────────────────────────────────────────────────────
String        carNumber    = "";
unsigned long lastTestTime = 0;
const unsigned long COOLDOWN_MS = 8000;

// ─────────────────────────────────────────────────────────────────────────
class BLECallbacks : public BLEServerCallbacks {
  void onConnect(BLEServer* s) {
    bleConnected = true;
    DBG.println("[BLE] Python connected!");
  }
  void onDisconnect(BLEServer* s) {
    bleConnected = false;
    DBG.println("[BLE] Disconnected — restarting advertising...");
    BLEDevice::startAdvertising();
  }
};

// ─────────────────────────────────────────────────────────────────────────
void runTest();

void setup() {
  // Both Serial and Serial0 — covers all USB CDC configurations
  Serial.begin(115200);
  Serial0.begin(115200);
  delay(1000);   // give USB time to enumerate

  DBG.println("============================================");
  DBG.println("  Car Pollution System — ESP32-S3 BLE");
  DBG.println("============================================");
  DBG.println("  MQ7=GPIO19  MQ135=GPIO20");
  DBG.println("  TCRT_DO=GPIO42  TCRT_AO=GPIO41");
  DBG.println("============================================");

  pinMode(MQ7_DO,   INPUT);
  pinMode(MQ135_DO, INPUT);
  pinMode(TCRT_DO,  INPUT_PULLUP);
  pinMode(TCRT_AO,  INPUT);

  // BLE setup
  BLEDevice::init("PollutionTester");
  pServer = BLEDevice::createServer();
  pServer->setCallbacks(new BLECallbacks());

  BLEService* svc = pServer->createService(SERVICE_UUID);
  pCharacteristic = svc->createCharacteristic(
    CHARACTERISTIC_UUID,
    BLECharacteristic::PROPERTY_READ   |
    BLECharacteristic::PROPERTY_NOTIFY |
    BLECharacteristic::PROPERTY_INDICATE
  );
  pCharacteristic->addDescriptor(new BLE2902());
  svc->start();

  BLEDevice::getAdvertising()->addServiceUUID(SERVICE_UUID);
  BLEDevice::getAdvertising()->setScanResponse(true);
  BLEDevice::startAdvertising();

  DBG.println("[BLE] Broadcasting as 'PollutionTester'");
  DBG.println("      Run: python ble_server.py on your PC\n");

  DBG.println("[WARMUP] 60s — sensors heating up...");
  for (int i = 60; i > 0; i -= 10) {
    DBG.printf("  %ds remaining...\n", i);
    delay(10000);
  }
  DBG.println("[WARMUP] Done! System ready.\n");
  DBG.println("============================================");
  DBG.println("  TYPE car number here + Enter to test");
  DBG.println("  Example: MH12AB1234");
  DBG.println("============================================\n");
}

// ─────────────────────────────────────────────────────────────────────────
// Read from whichever Serial port has data (handles all ESP32-S3 USB modes)
// ─────────────────────────────────────────────────────────────────────────
String readSerialLine() {
  // Check both Serial (USB CDC) and Serial0 (UART0)
  HardwareSerial* src = nullptr;
  if (Serial.available())  src = (HardwareSerial*)&Serial;
  if (Serial0.available()) src = (HardwareSerial*)&Serial0;
  if (!src) return "";

  String line = src->readStringUntil('\n');
  line.trim();
  line.replace("\r", "");
  line.toUpperCase();
  return line;
}

// ─────────────────────────────────────────────────────────────────────────
void loop() {
  String input = readSerialLine();

  if (input.length() > 0) {
    DBG.print("[DEBUG] Received: '");
    DBG.print(input);
    DBG.print("' (");
    DBG.print(input.length());
    DBG.println(" chars)");
  }

  if (input.length() >= 4) {
    carNumber = input;
    DBG.print("[INPUT] Car number: ");
    DBG.println(carNumber);
    runTest();
  } else if (input.length() > 0) {
    DBG.println("[INPUT] Too short — type at least 4 characters.");
  }

  delay(100);
}

// ─────────────────────────────────────────────────────────────────────────
void runTest() {
  lastTestTime = millis();

  DBG.println("\n========================================");
  DBG.print("  Testing car: ");
  DBG.println(carNumber);
  DBG.println("========================================");
  delay(500);

  bool mq7High   = (digitalRead(MQ7_DO)   == HIGH);
  bool mq135High = (digitalRead(MQ135_DO) == HIGH);
  int  tcrtAO    = analogRead(TCRT_AO);

  float coPPM = mq7High   ? 400.0 : 150.0;
  float aqi   = mq135High ? 220.0 : 100.0;

  DBG.println("\n  --- Sensor Readings ---");
  DBG.printf("  MQ7   DO=%s → CO: %.0f ppm\n",  mq7High   ? "HIGH (exceeded)" : "LOW (ok)", coPPM);
  DBG.printf("  MQ135 DO=%s → AQI: %.0f\n",     mq135High ? "HIGH (exceeded)" : "LOW (ok)", aqi);
  DBG.printf("  TCRT  DO=%s | AO=%d\n",
    digitalRead(TCRT_DO) == LOW ? "LOW (vehicle present)" : "HIGH (clear)", tcrtAO);

  bool pass = !mq7High && !mq135High;
  DBG.println("\n  --- Quick Result ---");
  DBG.printf("  CO  : %s\n", !mq7High   ? "PASS" : "FAIL");
  DBG.printf("  AQI : %s\n", !mq135High ? "PASS" : "FAIL");
  DBG.printf("  OVERALL: %s\n\n", pass ? "PASS" : "FAIL");

  // Build JSON
  StaticJsonDocument<512> doc;
  doc["car_number"]          = carNumber;
  doc["co_ppm"]              = coPPM;
  doc["air_quality_index"]   = aqi;
  doc["vehicle_detected"]    = true;
  doc["mq7_threshold_hit"]   = mq7High;
  doc["mq135_threshold_hit"] = mq135High;
  doc["tcrt_analog"]         = tcrtAO;
  doc["vehicle_category"]    = "passenger_car";
  doc["fuel_type"]           = "petrol";
  doc["bs_norm"]             = "bs6";

  String jsonStr;
  serializeJson(doc, jsonStr);

  if (bleConnected) {
    pCharacteristic->setValue(jsonStr.c_str());
    pCharacteristic->notify();
    DBG.println("  [BLE] Sent to PC!");
  } else {
    DBG.println("  [BLE] PC not connected. Raw JSON:");
    DBG.println(jsonStr);
  }

  carNumber = "";
  DBG.println("\nReady for next car.\n");
}