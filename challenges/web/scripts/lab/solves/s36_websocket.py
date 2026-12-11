"""36 WebSocket: the HTTP side checks roles; the message handler does not."""
import asyncio
import json
import websockets
from common import step, show, find_flag, done


async def main():
    async with websockets.connect("ws://127.0.0.1:5006/chat") as ws:
        show("hello", await ws.recv())
        step("Unknown action -> the server lists what it supports")
        await ws.send(json.dumps({"action": "help"}))
        show("help", await ws.recv())
        step("Read our allowed room")
        await ws.send(json.dumps({"action": "history", "room": "general"}))
        show("general", await ws.recv())
        step("Ask for a room we were never offered")
        await ws.send(json.dumps({"action": "history", "room": "admins"}))
        msg = await ws.recv()
        show("admins", msg)
        return find_flag(msg)

done(asyncio.run(main()))
