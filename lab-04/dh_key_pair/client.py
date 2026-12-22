import base64
import socket
from exchange import ADDRESS, PUBLIC_FILE, confirm, derive, new_key, proof, public_bytes


def main():
    private = new_key()
    with socket.create_connection(ADDRESS, timeout=15) as conn, conn.makefile("rb") as stream:
        key = derive(private, PUBLIC_FILE.read_bytes())
        conn.sendall(base64.b64encode(public_bytes(private)) + b"\n" + proof(key, b"client"))
        confirm(stream, key, b"server")


if __name__ == "__main__":
    main()
