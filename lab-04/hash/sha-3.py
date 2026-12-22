import hashlib


if __name__ == "__main__":
    data = input("Text: ").encode("utf-8")
    print("SHA3-256:", hashlib.sha3_256(data).hexdigest())
