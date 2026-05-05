import socket
import threading
import subprocess
from datetime import datetime

target = input("Cible: ")
open_ports = []

def scan_port(port):
    try:
        s = socket.socket()
        s.settimeout(1)
        result = s.connect_ex((target, port))
        if result == 0:
            print(f"[+] Port ouvert: {port}")
            open_ports.append(port)
        s.close()
    except:
        pass

def banner_grab(port):
    try:
        s = socket.socket()
        s.settimeout(1)
        s.connect((target, port))
        banner = s.recv(1024)
        return banner.decode(errors="ignore")
    except:
        return "Inconnu"

def detect_os():
    output = subprocess.getoutput(f"ping -c 1 {target}")
    if "ttl=64" in output:
        return "Linux"
    elif "ttl=128" in output:
        return "Windows"
    else:
        return "Inconnu"

# 🔍 Scan multi-thread
threads = []

for port in range(1, 1025):
    t = threading.Thread(target=scan_port, args=(port,))
    t.start()
    threads.append(t)

for t in threads:
    t.join()

# 🧠 OS detection
os_detected = detect_os()
print(f"OS probable: {os_detected}")

# 📊 Rapport HTML
with open("rapport.html", "w") as f:
    f.write("<html><body>")
    f.write(f"<h1>Scan de {target}</h1>")
    f.write(f"<p>OS probable: {os_detected}</p>")
    f.write("<ul>")

    for port in open_ports:
        banner = banner_grab(port)
        f.write(f"<li>Port {port} - {banner}</li>")

    f.write("</ul></body></html>")

print("Rapport généré: rapport.html")