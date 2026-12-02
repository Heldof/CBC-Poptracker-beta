#!/usr/bin/env python3
"""Fake UAT server for testing the tab switching without the game. Needs: pip install websockets"""
import asyncio, json, sys
import websockets

VARS = {}
CLIENTS = set()

def pack(*cmds): return json.dumps(list(cmds))

async def handler(ws):
    CLIENTS.add(ws)
    print("PopTracker connected")
    await ws.send(pack({"cmd": "Info", "protocol": 0, "name": "CBC fake UAT", "version": "0", "features": [], "slots": []}))
    try:
        async for msg in ws:
            try:
                cmds = json.loads(msg)
            except ValueError:
                await ws.close(); return
            out = []
            for c in cmds:
                if c.get("cmd") == "Sync":
                    if c.get("slot"): out.append({"cmd": "ErrorReply", "name": "Sync", "argument": "slot", "reason": "bad value"})
                    else: out += [{"cmd": "Var", "name": k, "value": v} for k, v in VARS.items()]
                else:
                    out.append({"cmd": "ErrorReply", "name": str(c.get("cmd", "")), "reason": "unknown cmd"})
            if out: await ws.send(pack(*out))
    finally:
        CLIENTS.discard(ws)
        print("PopTracker disconnected")

async def stdin_loop():
    loop = asyncio.get_running_loop()
    while True:
        line = (await loop.run_in_executor(None, sys.stdin.readline)).strip()
        if not line: continue
        VARS["area"] = line
        for ws in list(CLIENTS):
            await ws.send(pack({"cmd": "Var", "name": "area", "value": line}))
        print("area =", line)

async def main():
    async with websockets.serve(handler, "localhost", 65399):
        print("fake UAT server on ws://localhost:65399 - type an area name:")
        await stdin_loop()

asyncio.run(main())
