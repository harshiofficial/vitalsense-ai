================================================================================
  VITALSENSE AI — EXE OF IMPLEMENTATION
================================================================================

FILE: VitalSense_AI.exe  (7 MB)

HOW TO RUN THE EXE:
  1. Make sure Bluetooth is ON on your PC
  2. Make sure ESP32 is powered on
  3. Open a terminal and run:  npm run dev
     (This starts the web app on http://localhost:3000)
  4. Double-click VitalSense_AI.exe
     OR run from terminal: VitalSense_AI.exe

WHAT THE EXE DOES:
  - Checks and installs missing Python dependencies
  - Starts the WebSocket server (port 8765)
  - Connects to ESP32 via Bluetooth BLE
  - Opens your browser to http://localhost:3000

REQUIREMENTS TO RUN EXE:
  - Windows 10/11
  - Python 3.9+ installed (for websocket_server.py)
  - Node.js 18+ installed (for npm run dev)
  - Bluetooth enabled
  - ESP32 flashed with improved_sensor_accuracy.ino

NOTE: The EXE is a launcher only. The full project files
      (websocket_server.py, ml_training/, components/, etc.)
      must be in the same folder as the EXE.

HOW EXE WAS CREATED:
  pip install pyinstaller
  pyinstaller --onefile --name "VitalSense_AI" launcher.py

================================================================================
