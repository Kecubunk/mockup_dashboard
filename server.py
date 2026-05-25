import subprocess
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import json

app = FastAPI()

# Allow CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/scan")
def scan_wifi():
    try:
        # Run nmcli to scan. -t (terse), -f (fields)
        result = subprocess.run(
            ["nmcli", "-t", "-f", "SSID", "dev", "wifi", "list"], 
            capture_output=True, text=True, check=True
        )
        # Using a safer approach for splitting lines
        ssids = list(set([line for line in result.stdout.splitlines() if line]))
        return {"networks": ssids}
    except subprocess.CalledProcessError as e:
        return {"error": str(e)}

@app.get("/bt-scan")
def scan_bt():
    try:
        # Get list of known/paired devices
        result = subprocess.run(
            ["bluetoothctl", "devices"],
            capture_output=True, text=True
        )
        devices = []
        for line in result.stdout.splitlines():
            # Format: Device <MAC> <Name>
            parts = line.split(" ", 2)
            if len(parts) >= 3:
                devices.append(parts[2])
        return {"devices": devices}
    except Exception as e:
        return {"error": str(e)}

@app.get("/bt-status")
def get_bt_status():
    try:
        # Use bluetoothctl to show connected devices
        result = subprocess.run(
            ["bluetoothctl", "info"],
            capture_output=True, text=True
        )
        # Simplified check for demonstration, parsing output of bluetoothctl info
        if "Connected: yes" in result.stdout:
            # Try to extract device name
            name_line = [line for line in result.stdout.splitlines() if "Name:" in line]
            name = name_line[0].split("Name:")[1].strip() if name_line else "Unknown"
            return {"status": "connected", "device": name}
        return {"status": "none", "device": None}
    except Exception:
        return {"status": "none", "device": None}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
