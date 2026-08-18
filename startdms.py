import os
import sys
import time
import signal
import subprocess
import requests

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SERVER_FILE = os.path.join(BASE_DIR, "DMS_Server", "app.py")
CLIENT_FILE = os.path.join(BASE_DIR, "DMS_Client", "main.py")

SERVER_URL = "http://127.0.0.1:5000"

server_process = None


def server_running():
    try:
        requests.get(SERVER_URL, timeout=1)
        return True
    except:
        return False


# Start server if not running
if not server_running():

    server_process = subprocess.Popen(
        [sys.executable, SERVER_FILE],
        cwd=os.path.join(BASE_DIR, "DMS_Server"),
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
    )

    print("Starting Server...")

    while not server_running():
        time.sleep(0.5)

    print("Server Started")


# Run Client
client_process = subprocess.Popen(
    [sys.executable, CLIENT_FILE],
    cwd=os.path.join(BASE_DIR, "DMS_Client")
)

# Wait until client closes
client_process.wait()


# Stop server if this launcher started it
if server_process:

    print("Stopping Server...")

    server_process.send_signal(signal.CTRL_BREAK_EVENT)

    try:
        server_process.wait(timeout=5)
    except:
        server_process.kill()

print("Application Closed")