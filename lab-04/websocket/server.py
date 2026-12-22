import asyncio
import base64
import json
import random

from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from tornado.ioloop import PeriodicCallback
from tornado.web import Application
from tornado.websocket import WebSocketClosedError, WebSocketHandler

clients = set()
fruits = ("apple", "banana", "orange", "grape", "melon")


class FruitStream(WebSocketHandler):
    def open(self):
        clients.add(self)
        print(f"Client connected. Total: {len(clients)}", flush=True)

    def on_close(self):
        clients.discard(self)


async def broadcast():
    fruit = random.choice(fruits)
    for client in tuple(clients):
        try:
            await client.write_message(fruit)
        except WebSocketClosedError:
            clients.discard(client)
    if clients:
        print(f"Sent {fruit} to {len(clients)} clients.", flush=True)


class EncryptService(WebSocketHandler):
    def open(self):
        self.key = get_random_bytes(32)

    async def on_message(self, message):
        if not isinstance(message, str):
            self.close(1003, "Text only")
            return
        cipher = AES.new(self.key, AES.MODE_GCM, nonce=get_random_bytes(12))
        data, tag = cipher.encrypt_and_digest(message.encode("utf-8"))
        fields = {"nonce": cipher.nonce, "ciphertext": data, "tag": tag}
        await self.write_message(json.dumps({
            name: base64.b64encode(value).decode("ascii") for name, value in fields.items()
        }))


async def main():
    app = Application([(r"/websocket/?", FruitStream), (r"/encrypt/?", EncryptService)],
                      websocket_max_message_size=65536)
    app.listen(8888, address="127.0.0.1")
    timer = PeriodicCallback(broadcast, 3000)
    timer.start()
    print("Ready on 127.0.0.1:8888: /websocket and /encrypt", flush=True)
    await asyncio.Event().wait()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Server stopped.")
