# Lab 04 · Sockets, key exchange and hashing

**Lý Vạn Kha · 2380600948**

Four Python terminal exercises and four extensions. All servers listen on the local computer. Use sample messages only.

## Windows setup

Open the repository folder in File Explorer, right-click and select **Open in Terminal**. In PowerShell, run these commands once from the folder containing this README.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\lab-04\requirements.txt
```

Use Python 3.10 or newer. Open each additional terminal in the same folder. Keep the server terminal open while using its clients. Stop a server with Ctrl+C.

## Extensions 1–3 · Desktop

```powershell
.\.venv\Scripts\python.exe .\lab-04\desktop.py
```

- **Encrypted chat** — Start the server, then clients A and B. Wait for both to connect. Send a message from A and reply from B.
- **Diffie-Hellman** — Start the server, wait for Ready, then start the client. Look for matching fingerprints and confirmation on both sides. Start both again for a new exchange.
- **Hash functions** — Enter text and calculate all five results. Compare the two MD5 values.

The desktop uses the same Python programs and ports as the terminal exercises. Stop the corresponding server before switching between desktop and terminal.

## 1 · TCP chat with AES and RSA

Run each line in a separate terminal, server first.

```powershell
.\.venv\Scripts\python.exe .\lab-04\aes_rsa_socket\server.py
.\.venv\Scripts\python.exe .\lab-04\aes_rsa_socket\client.py
.\.venv\Scripts\python.exe .\lab-04\aes_rsa_socket\client.py
```

Each client generates an RSA-2048 key pair. The server wraps a separate AES-128 key for each client with RSA-OAEP and SHA-256. The server decrypts incoming messages and encrypts them for the other clients. TCP port 12345 uses length-prefixed frames. Type `exit` to disconnect.

This lab uses AES-GCM in place of the handout's CBC example to authenticate messages. The server can read messages and the demonstration does not authenticate peer identities.

## 2 · Diffie-Hellman

Run the server and wait for the public key file before starting the client in a second terminal.

```powershell
.\.venv\Scripts\python.exe .\lab-04\dh_key_pair\server.py
.\.venv\Scripts\python.exe .\lab-04\dh_key_pair\client.py
```

The server writes `server_public_key.pem` next to its script. The client returns its public key over TCP port 12346. Both peers use the same group modulus (correcting the formula on page 131), derive a key with HKDF-SHA256 and exchange HMAC confirmations. They display a fingerprint instead of the secret. Both processes exit after one exchange. Private keys stay in memory.

## 3 · Hash functions

Run each script in turn and enter the same text when prompted.

```powershell
.\.venv\Scripts\python.exe .\lab-04\hash\md5_hash.py
.\.venv\Scripts\python.exe .\lab-04\hash\md5_library.py
.\.venv\Scripts\python.exe .\lab-04\hash\sha-256.py
.\.venv\Scripts\python.exe .\lab-04\hash\sha-3.py
.\.venv\Scripts\python.exe .\lab-04\hash\blake2.py
```

For `abc`, both MD5 programs should print `900150983cd24fb0d6963f7d28e17f72`. The manual implementation corrects the fixed rotation, constant and output byte order shown on page 144. MD5 is included for coursework only. The other scripts compute SHA-256, SHA3-256 and BLAKE2b-512.

## 4 · Tornado WebSocket and extension 4

Start the server once. Run two fruit clients and the AES client in separate terminals.

```powershell
.\.venv\Scripts\python.exe .\lab-04\websocket\server.py
.\.venv\Scripts\python.exe .\lab-04\websocket\client.py
.\.venv\Scripts\python.exe .\lab-04\websocket\client.py
.\.venv\Scripts\python.exe .\lab-04\websocket\aes_client.py
```

- `ws://127.0.0.1:8888/websocket/` broadcasts the same random fruit to all connected listeners every three seconds.
- `ws://127.0.0.1:8888/encrypt` receives text and returns Base64-encoded nonce, ciphertext and tag. The AES-256-GCM key lives on the server for one connection. The client receives the encrypted result only. Input travels as plaintext over local WebSocket. Type `exit` to quit.

## Automated checks

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s .\lab-04 -v
```

The unit tests cover TCP framing, AES round trips and rejection of modified data, matching DH keys and manual MD5 against hashlib. Use the steps above for the live multi-client and desktop checks.
