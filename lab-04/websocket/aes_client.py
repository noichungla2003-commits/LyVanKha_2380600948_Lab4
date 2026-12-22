import asyncio
import json
from tornado.websocket import websocket_connect


async def main():
    socket = await websocket_connect("ws://127.0.0.1:8888/encrypt")
    try:
        while True:
            message = await asyncio.to_thread(input, "Message (exit to quit): ")
            if message == "exit":
                break
            await socket.write_message(message)
            reply = await socket.read_message()
            if reply is None:
                print("Server closed the connection.")
                break
            print(json.dumps(json.loads(reply), indent=2), flush=True)
    finally:
        socket.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (EOFError, KeyboardInterrupt):
        print("Client stopped.")
