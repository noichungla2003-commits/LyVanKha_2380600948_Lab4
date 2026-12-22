"""Length-prefixed TCP frames and authenticated chat messages."""
import struct

from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.Hash import SHA256
from Crypto.Random import get_random_bytes

ADDRESS = ("127.0.0.1", 12345)
LIMIT = 65536


def send_frame(sock, data):
    if not 0 < len(data) <= LIMIT:
        raise ValueError("Invalid frame length")
    sock.sendall(struct.pack("!I", len(data)) + data)


def read_exact(sock, size):
    data = bytearray()
    while len(data) < size:
        chunk = sock.recv(size - len(data))
        if not chunk:
            raise EOFError("Peer disconnected")
        data.extend(chunk)
    return bytes(data)


def receive_frame(sock):
    size, = struct.unpack("!I", read_exact(sock, 4))
    if not 0 < size <= LIMIT:
        raise ValueError("Invalid frame length")
    return read_exact(sock, size)


def oaep(key):
    return PKCS1_OAEP.new(key, hashAlgo=SHA256)


def encrypt(key, message):
    nonce = get_random_bytes(12)
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    data, tag = cipher.encrypt_and_digest(message.encode("utf-8"))
    return nonce + tag + data


def decrypt(key, packet):
    if len(packet) < 28:
        raise ValueError("Incomplete message")
    cipher = AES.new(key, AES.MODE_GCM, nonce=packet[:12])
    return cipher.decrypt_and_verify(packet[28:], packet[12:28]).decode("utf-8")
