import asyncio
from tornado.websocket import websocket_connect


async def main():
    while True:
        try:
            socket = await websocket_connect("ws://127.0.0.1:8888/websocket/")
            print("Connected. Waiting for fruit...", flush=True)
            while (message := await socket.read_message()) is not None:
                print("Received:", message, flush=True)
        except OSError as error:
            print(error)
        print("Reconnecting in 3 seconds...", flush=True)
        await asyncio.sleep(3)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Client stopped.")
