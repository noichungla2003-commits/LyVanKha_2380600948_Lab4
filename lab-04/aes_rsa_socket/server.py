import socket
import threading

from Crypto.PublicKey import RSA
from Crypto.Random import get_random_bytes

from protocol import ADDRESS, decrypt, encrypt, oaep, receive_frame, send_frame

clients = {}
lock = threading.Lock()


def broadcast(sender, message):
    with lock:
        recipients = list(clients.items())
    for peer, (key, writer) in recipients:
        if peer is sender:
            continue
        try:
            with writer:
                send_frame(peer, encrypt(key, message))
        except OSError:
            peer.close()


def handle(conn, address):
    try:
        conn.settimeout(20)
        public = RSA.import_key(receive_frame(conn))
        if public.has_private() or public.size_in_bits() != 2048:
            raise ValueError("Expected an RSA-2048 public key")
        key = get_random_bytes(16)
        send_frame(conn, oaep(public).encrypt(key))
        conn.settimeout(None)
        with lock:
            clients[conn] = (key, threading.Lock())
        print(f"Connected: {address}", flush=True)
        while True:
            message = decrypt(key, receive_frame(conn))
            if message == "exit":
                break
            print(f"{address}: {len(message)} characters", flush=True)
            broadcast(conn, message)
    except (EOFError, OSError, ValueError, TypeError, IndexError) as error:
        print(f"{address}: {error}", flush=True)
    finally:
        with lock:
            clients.pop(conn, None)
        conn.close()
        print(f"Disconnected: {address}", flush=True)


def main():
    with socket.create_server(ADDRESS) as server:
        print(f"Chat listening on {ADDRESS}", flush=True)
        while True:
            conn, address = server.accept()
            threading.Thread(target=handle, args=(conn, address), daemon=True).start()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Server stopped.")
