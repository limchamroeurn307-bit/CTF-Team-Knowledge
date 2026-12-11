#!/usr/bin/env python3
"""36 WEBSOCKET demo on ws://127.0.0.1:5006/chat

The HTTP login page checks roles; the WebSocket handler forgot to. Any connected
client can send {"action": "history", "room": "admins"}.
INTENTIONALLY VULNERABLE.
"""
import asyncio
import json
import sys
from pathlib import Path

import websockets

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from flags import FLAGS  # noqa: E402

ROOMS = {"general": ["welcome!"], "admins": [f"deploy key: {FLAGS['36']}"]}


async def handler(ws):
    await ws.send(json.dumps({"hello": "guest", "rooms_you_can_join": ["general"]}))
    async for msg in ws:
        try:
            m = json.loads(msg)
        except json.JSONDecodeError:
            await ws.send(json.dumps({"error": "send JSON"}))
            continue
        if m.get("action") == "history":
            room = m.get("room", "general")
            await ws.send(json.dumps({"room": room, "messages": ROOMS.get(room, [])}))
        elif m.get("action") == "say":
            ROOMS["general"].append(str(m.get("text", ""))[:200])
            await ws.send(json.dumps({"ok": True}))
        else:
            await ws.send(json.dumps({"error": "unknown action", "actions": ["history", "say"]}))


async def main():
    async with websockets.serve(handler, "127.0.0.1", 5006):
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
