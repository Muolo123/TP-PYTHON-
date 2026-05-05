import socket
import threading
from datetime import datetime
import time

BLOCKLIST_FILE = "blocklist.txt"

stats = {
    "requests": 0,
    "bytes": 0
}

def load_blocklist():
    with open(BLOCKLIST_FILE, "r") as f:
        return [line.strip() for line in f.readlines()]

def handle_client(client_socket):
    global stats

    try:
        request = client_socket.recv(4096)
        if not request:
            return

        request_line = request.split(b'\n')[0].decode()
        method, url, _ = request_line.split()

        host = url.split("/")[2]

        print(f"[+] {method} {host}")

        # 🔴 Vérification blocklist
        blocklist = load_blocklist()
        for blocked in blocklist:
            if blocked in host:
                response = b"HTTP/1.1 403 Forbidden\r\n\r\nBlocked"
                client_socket.send(response)
                client_socket.close()
                return

        # 🌍 Connexion serveur réel
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.connect((host, 80))
        server_socket.send(request)

        while True:
            data = server_socket.recv(4096)
            if not data:
                break
            client_socket.send(data)
            stats["bytes"] += len(data)

        # 📜 Log
        with open("proxy.log", "a") as f:
            f.write(f"[{datetime.now()}] {method} {url}\n")

        stats["requests"] += 1

    except Exception as e:
        print("Erreur:", e)

    finally:
        client_socket.close()

def stats_thread():
    while True:
        time.sleep(10)
        print(f"[STATS] Req: {stats['requests']} | KB: {stats['bytes']/1024:.2f}")

def start_proxy():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(("0.0.0.0", 8888))
    server.listen(100)

    print("Proxy en écoute sur le port 8888...")

    threading.Thread(target=stats_thread, daemon=True).start()

    while True:
        client_socket, addr = server.accept()
        thread = threading.Thread(target=handle_client, args=(client_socket,))
        thread.start()

start_proxy()