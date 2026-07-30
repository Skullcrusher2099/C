# DIY Pollution Under Control (PUC) Monitoring & AI Diagnostic System[cite: 1]

An open-source, IoT-enabled prototype that mimics commercial Pollution Under Control (PUC) testing stations[cite: 1]. This system gathers vehicle identification via OBD-II, measures exhaust gases and smoke density using micro-sensors, captures visual compliance evidence, evaluates emission thresholds, and leverages a cloud AI agent for automated diagnostics and database logging[cite: 1].

## Features[cite: 1]

* **Automated Vehicle ID Retrieval:** Connects via an ELM327 OBD-II adapter to extract vehicle information and parameters[cite: 1].
* **Exhaust & Smoke Sensing:** Monitors Carbon Monoxide ($CO$), Hydrocarbons ($HC$), and smoke opacity using affordable microcontroller-compatible sensors[cite: 1].
* **Visual Audit:** Snaps live compliance photographs during the testing sequence using an ESP32-CAM module[cite: 1].
* **AI-Powered Diagnostics:** Automatically routes sensor data through a cloud AI API to generate detailed performance analyses and emission explanations[cite: 1].
* **Cloud Database Logging:** Securely syncs test records, timestamps, and pass/fail statuses for remote tracking[cite: 1].

## Hardware Bill of Materials (BOM)[cite: 1]

| Component[cite: 1] | Estimated Price (INR)[cite: 1] | Function[cite: 1] |
| :--- | :--- | :--- |
| **ESP32 Development Board**[cite: 1] | ₹400 – ₹600[cite: 1] | Main microcontroller for processing sensor inputs and Wi-Fi data transmission[cite: 1]. |
| **ESP32-CAM Module (OV2640)**[cite: 1] | ₹550 – ₹700[cite: 1] | Captures visual compliance photos of the vehicle during testing[cite: 1]. |
| **ELM327 Bluetooth OBD-II Scanner**[cite: 1] | ₹550 – ₹999[cite: 1] | Plugs into the car dashboard to query vehicle computer data (VIN & fuel type)[cite: 1]. |
| **MQ-7 Gas Sensor Module**[cite: 1] | ₹120 – ₹150[cite: 1] | Detects carbon monoxide ($CO$) and hydrocarbon ($HC$) levels in exhaust samples[cite: 1]. |
| **TCRT5000 IR Sensor / Opacity Tube**[cite: 1] | ₹50 – ₹100[cite: 1] | Measures light blockage for smoke density tracking[cite: 1]. |
| **AI Agent API Cost (Cloud LLM)**[cite: 1] | ₹0 – ₹100 / month[cite: 1] | Processes numerical results to generate diagnostic summaries[cite: 1]. |
| **Total Estimated Initial Cost**[cite: 1] | **₹1,670 – ₹2,549**[cite: 1] | *(One-time hardware setup)*[cite: 1] |

## Step-by-Step Build & Setup Guide[cite: 1]

### Step 1: Physical Circuit Assembly[cite: 1]
1. Mount the **ESP32 Development Board** and power it using a stable 5V source[cite: 1].
2. Wire the **MQ-7 Sensor** VCC to 5V, GND to GND, and its Analog Output (AOUT) to an analog pin (e.g., GPIO 34) on the ESP32 *(Allow 3–5 minutes for the sensor to preheat)*[cite: 1].
3. Connect the **TCRT5000 IR Sensor** output pin to a digital/analog GPIO input (e.g., GPIO 35) positioned across your testing tube[cite: 1].
4. Set up the **ESP32-CAM** module with an independent 5V power supply[cite: 1].

### Step 2: Establish OBD-II Communication[cite: 1]
1. Plug the **ELM327 Bluetooth OBD-II Adapter** into your car's under-dash diagnostic port[cite: 1].
2. Program the ESP32 to pair with the adapter via Bluetooth/Wi-Fi to automatically retrieve vehicle identifiers (VIN and fuel type) without manual entry[cite: 1].

### Step 3: Flash the Microcontroller Firmware[cite: 1]
1. Open the Arduino IDE and ensure the ESP32 board support package is installed[cite: 1].
2. Write or upload a script that initializes Wi-Fi, reads analog values from the sensor pins, captures a frame from the ESP32-CAM, and applies local pass/fail threshold logic[cite: 1].
3. Compile and flash the code onto your ESP32 board[cite: 1].

### Step 4: Configure the AI Backend & Database[cite: 1]
1. Set up a local or cloud-hosted Python server (using Flask or FastAPI) to receive incoming HTTP POST requests from your ESP32[cite: 1].
2. Integrate a cost-effective cloud AI API (such as Gemini Flash or GPT-4o-mini) into your server script to parse numerical readings into detailed diagnostic reports[cite: 1].
3. Connect your backend server to a cloud database (such as Firebase Firestore or MongoDB Atlas) to store test logs, timestamps, and results[cite: 1].
