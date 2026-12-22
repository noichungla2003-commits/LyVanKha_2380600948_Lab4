import base64
import socket
from exchange import ADDRESS, PUBLIC_FILE, confirm, derive, new_key, proof, public_bytes


def main():
    with socket.create_server(ADDRESS) as server:
        private = new_key()
        PUBLIC_FILE.write_bytes(public_bytes(private))
        print("Ready: server_public_key.pem created. Start the client.", flush=True)
        conn, _ = server.accept()
        with conn, conn.makefile("rb") as stream:
            conn.settimeout(15)
            pem = base64.b64decode(stream.readline(4096).strip(), validate=True)
            key = derive(private, pem)
            confirm(stream, key, b"client")
            conn.sendall(proof(key, b"server"))


if __name__ == "__main__":
    main()
