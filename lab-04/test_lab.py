"""Run from lab-04 with python -m unittest -v."""
import hashlib
import socket
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from Crypto.Random import get_random_bytes
from hash.md5_hash import md5

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "aes_rsa_socket"))
sys.path.insert(0, str(ROOT / "dh_key_pair"))
from protocol import decrypt, encrypt, receive_frame, send_frame
from exchange import derive, new_key, public_bytes


class LabTests(unittest.TestCase):
    def test_md5(self):
        for data in (b"", b"abc", "Đại học HUTECH".encode(), bytes(range(256)),
                     *(b"a" * n for n in (55, 56, 63, 64, 65, 120, 1024))):
            with self.subTest(size=len(data)):
                self.assertEqual(md5(data), hashlib.md5(data).hexdigest())

    def test_framing(self):
        left, right = socket.socketpair()
        with left, right:
            for data in (b"one", b"two" * 1024):
                send_frame(left, data)
            self.assertEqual(receive_frame(right), b"one")
            self.assertEqual(receive_frame(right), b"two" * 1024)

    def test_chat(self):
        key = get_random_bytes(16)
        packet = encrypt(key, "Xin chào")
        self.assertEqual(decrypt(key, packet), "Xin chào")
        with self.assertRaises(ValueError):
            decrypt(key, packet[:-1] + bytes([packet[-1] ^ 1]))

    def test_dh(self):
        a, b = new_key(), new_key()
        with patch("builtins.print"):
            self.assertEqual(derive(a, public_bytes(b)), derive(b, public_bytes(a)))


if __name__ == "__main__":
    unittest.main()
