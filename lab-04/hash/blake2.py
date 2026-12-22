import hashlib


if __name__ == "__main__":
    data = input("Text: ").encode("utf-8")
    print("BLAKE2b:", hashlib.blake2b(data).hexdigest())
