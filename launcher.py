"""
VitalSense AI - Launcher
Starts the WebSocket server and opens the web app in browser.
"""
import subprocess
import sys
import os
import time
import webbrowser
import threading

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def print_banner():
    print("=" * 60)
    print("   VITALSENSE AI - Anemia Diagnostic Suite")
    print("   Launcher v2.0")
    print("=" * 60)
    print()

def check_dependencies():
    print("[1/3] Checking dependencies...")
    missing = []
    for pkg in ["websockets", "bleak", "sklearn", "joblib", "numpy"]:
        try:
            __import__(pkg if pkg != "sklearn" else "sklearn")
        except ImportError:
            missing.append(pkg if pkg != "sklearn" else "scikit-learn")
    if missing:
        print(f"  Installing missing packages: {', '.join(missing)}")
        subprocess.run([sys.executable, "-m", "pip", "install"] + missing, check=True)
    print("  Dependencies OK")

def start_websocket_server():
    print("[2/3] Starting WebSocket server...")
    server_path = os.path.join(BASE_DIR, "websocket_server.py")
    proc = subprocess.Popen(
        [sys.executable, server_path],
        cwd=BASE_DIR,
        creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == "nt" else 0
    )
    time.sleep(3)
    print("  WebSocket server running on ws://localhost:8765")
    return proc

def open_browser():
    time.sleep(4)
    print("[3/3] Opening browser...")
    webbrowser.open("http://localhost:3000")
    print("  Browser opened at http://localhost:3000")

def main():
    print_banner()
    check_dependencies()

    print()
    print("NOTE: Make sure 'npm run dev' is running in a separate terminal.")
    print("      If not, open a terminal and run: npm run dev")
    print()

    ws_proc = start_websocket_server()

    t = threading.Thread(target=open_browser, daemon=True)
    t.start()

    print()
    print("=" * 60)
    print("  VitalSense AI is running!")
    print("  Web App:    http://localhost:3000")
    print("  WebSocket:  ws://localhost:8765")
    print()
    print("  Press Ctrl+C to stop the server")
    print("=" * 60)

    try:
        ws_proc.wait()
    except KeyboardInterrupt:
        print("\nShutting down...")
        ws_proc.terminate()
        print("Server stopped.")

if __name__ == "__main__":
    main()
