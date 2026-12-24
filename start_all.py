import os
import subprocess
import sys
import threading
import time

SCRIPT = []

print("Kuru versiju startēt? 1-fake, 2-real")
atb = int(input("Atbilde: "))
if atb not in (1,2):
    print("Kuru versiju startēt? 1-fake, 2-real")
    atb = int(input("Atbilde: "))
if atb==1:
    SCRIPTS = [
        ("PLC", "plc_server.py"),
        ("WEB", os.path.join("website", "app.py")),
        ("CLIENT", "vision_client_fake.py")
    ]
elif atb==2:
    SCRIPTS = [
        ("PLC", "plc_server.py"),
        ("WEB", os.path.join("website", "app.py")),
        ("CLIENT", "vision_client_real.py")
    ]

folder = os.path.dirname(os.path.abspath(__file__))
env=dict(os.environ, PYTHONUTF8="1")
processes=[]

def print_logs(name, process):
    for line in process.stdout:
        print(f"[{name}] {line}", end="")

try:
    for name, file in SCRIPTS:
        process = subprocess.Popen(
            [sys.executable, "-u", file],
            cwd=folder, env=env,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            encoding="utf-8", errors="replace",
        )
        processes.append(process)
        threading.Thread(target=print_logs, args=(name, process), daemon=True).start()

    while all(p.poll() is None for p in processes):
        time.sleep(0.5)
    print("Viens no skriptiem beidza darbu, tiek apturēti arī visi pārējie.")
except KeyboardInterrupt:
    print("Tiek apturēti visi skripti.")
    time.sleep(2)
finally:
    for process in processes:
        if process.poll() is None:
            process.terminate()