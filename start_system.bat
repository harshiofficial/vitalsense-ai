@echo off
echo ============================================================
echo HemaPulse AI - System Startup Script
echo ============================================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo [ERROR] Virtual environment not found!
    echo Please run: python -m venv venv
    echo Then run: venv\Scripts\activate
    echo Then run: pip install -r requirements.txt
    pause
    exit /b 1
)

echo [1/3] Starting ML API Server...
start "HemaPulse API Server" cmd /k "venv\Scripts\activate && python ml_api_server.py"
timeout /t 3 /nobreak >nul

echo [2/3] Starting BLE Bridge (Optional - requires ESP32)...
echo Press Ctrl+C in the BLE Bridge window if ESP32 is not connected
start "HemaPulse BLE Bridge" cmd /k "venv\Scripts\activate && python ble_blynk_bridge.py"
timeout /t 3 /nobreak >nul

echo [3/3] Starting Web Application...
start "HemaPulse Web App" cmd /k "npm run dev"
timeout /t 5 /nobreak >nul

echo.
echo ============================================================
echo System Started Successfully!
echo ============================================================
echo.
echo Services running:
echo   - ML API Server:  http://localhost:5000
echo   - Web Application: http://localhost:3000
echo   - BLE Bridge:     Terminal window (if ESP32 connected)
echo.
echo Opening web browser...
timeout /t 2 /nobreak >nul
start http://localhost:3000
echo.
echo Press any key to stop all services...
pause >nul

echo.
echo Stopping services...
taskkill /FI "WindowTitle eq HemaPulse*" /T /F >nul 2>&1
echo Done!
