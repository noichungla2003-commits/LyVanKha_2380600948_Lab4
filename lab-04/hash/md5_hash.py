"""Educational MD5 implementation with no hash library."""
import math
import struct

MASK = 0xffffffff
ROTATIONS = (7, 12, 17, 22, 5, 9, 14, 20, 4, 11, 16, 23, 6, 10, 15, 21)
CONSTANTS = [int(abs(math.sin(i + 1)) * 2**32) for i in range(64)]


def md5(message):
    bit_count = len(message) * 8
    data = message + b"\x80"
    data += bytes((56 - len(data)) % 64) + struct.pack("<Q", bit_count)
    state = (0x67452301, 0xefcdab89, 0x98badcfe, 0x10325476)
    for words in struct.iter_unpack("<16I", data):
        a, b, c, d = state
        for i in range(64):
            if i < 16:
                f, index = (b & c) | (~b & d), i
            elif i < 32:
                f, index = (d & b) | (~d & c), (5 * i + 1) % 16
            elif i < 48:
                f, index = b ^ c ^ d, (3 * i + 5) % 16
            else:
                f, index = c ^ (b | ~d), (7 * i) % 16
            n = (a + f + CONSTANTS[i] + words[index]) & MASK
            shift = ROTATIONS[4 * (i // 16) + i % 4]
            rotated = (n << shift) | (n >> (32 - shift))
            a, b, c, d = d, (b + rotated) & MASK, b, c
        state = tuple((old + new) & MASK for old, new in zip(state, (a, b, c, d)))
    return struct.pack("<4I", *state).hex()


if __name__ == "__main__":
    print("MD5:", md5(input("Text: ").encode("utf-8")))
