import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from main import app
import threading
import time
import subprocess

def print_status():
    time.sleep(2)
    print("Checking server status...")
    try:
        import urllib.request
        response = urllib.request.urlopen('http://localhost:5000/api/test', timeout=2)
        print("Server is running! Response:", response.read().decode())
    except Exception as e:
        print("Error:", e)

if __name__ == '__main__':
    print("=" * 50)
    print("Music Recommendation System Starting...")
    print("=" * 50)
    t = threading.Thread(target=print_status, daemon=True)
    t.start()
    app.run(debug=False, host='127.0.0.1', port=5000)
