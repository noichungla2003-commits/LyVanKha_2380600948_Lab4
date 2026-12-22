import socket
import sys
import threading

from Crypto.PublicKey import RSA

from protocol import ADDRESS, LIMIT, decrypt, encrypt, oaep, receive_frame, send_frame


def connect():
    private = RSA.generate(2048)
    sock = socket.create_connection(ADDRESS, timeout=15)
    try:
        send_frame(sock, private.public_key().export_key())
        key = oaep(private).decrypt(receive_frame(sock))
        sock.settimeout(None)
        return sock, key
    except Exception:
        sock.close()
        raise


def send_input(sock, key):
    try:
        for line in sys.stdin:
            text = line.rstrip("\r\n")
            if not text:
                continue
            if len(text.encode("utf-8")) > LIMIT - 28:
                print("Message too long.", flush=True)
                continue
            send_frame(sock, encrypt(key, text))
            if text == "exit":
                return
    except OSError:
        return
    finally:
        try:
            sock.shutdown(socket.SHUT_WR)
        except OSError:
            pass


def main():
    sock, key = connect()
    with sock:
        print("Connected. Type a message or exit.", flush=True)
        threading.Thread(target=send_input, args=(sock, key), daemon=True).start()
        while True:
            print("Received:", decrypt(key, receive_frame(sock)), flush=True)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError, OSError, ValueError) as error:
        print("Chat closed:", error)
