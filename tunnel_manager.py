"""
Verinetic AI - Resilient Public Tunnel Manager
Maintains an auto-reconnecting reverse SSH tunnel to expose localhost:8080 to the public web.
"""

import subprocess
import re
import time
import os
import json

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATUS_FILE = os.path.join(BASE_DIR, "data", "tunnel_status.json")
LAUNCHPAD_FILE = r"C:\Users\Thanuja\.gemini\antigravity\brain\2cd79e42-9a0a-418c-a093-800245537b9e\verinetic_launchpad.html"

os.makedirs(os.path.join(BASE_DIR, "data"), exist_ok=True)

def update_status(url: str, active: bool):
    data = {
        "url": url,
        "active": active,
        "updated_at": time.time()
    }
    with open(STATUS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    if os.path.exists(LAUNCHPAD_FILE) and url:
        try:
            with open(LAUNCHPAD_FILE, "r", encoding="utf-8") as f:
                content = f.read()
            # Replace old lhr.life URL with new one
            updated = re.sub(r"https://[a-zA-Z0-9.-]+\.app\.lhr\.life", url, content)
            with open(LAUNCHPAD_FILE, "w", encoding="utf-8") as f:
                f.write(updated)
        except Exception as e:
            print(f"[Tunnel] Error updating launchpad: {e}")

def run_tunnel():
    cmd = [
        "ssh",
        "-R", "80:127.0.0.1:8080",
        "-o", "StrictHostKeyChecking=no",
        "-o", "ServerAliveInterval=15",
        "-o", "ServerAliveCountMax=3",
        "nokey@localhost.run"
    ]

    while True:
        print("[Tunnel] Starting SSH tunnel to localhost.run...")
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )

        current_url = None
        for line in proc.stdout:
            print(line, end="")
            match = re.search(r"(https://[a-zA-Z0-9.-]+\.app\.lhr\.life)", line)
            if match:
                current_url = match.group(1)
                print(f"\n>>> [TUNNEL ACTIVE]: {current_url} <<<\n")
                update_status(current_url, True)

        proc.wait()
        print("[Tunnel] Connection lost. Reconnecting in 3 seconds...")
        update_status(current_url or "", False)
        time.sleep(3)

if __name__ == "__main__":
    run_tunnel()
