import hashlib


if __name__ == "__main__":
    data = input("Text: ").encode("utf-8")
    print("MD5:", hashlib.md5(data).hexdigest())
