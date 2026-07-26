# -*- coding: utf-8 -*-
"""cdp-lite — a minimal Chrome DevTools Protocol client over a websocket.

Just enough to drive a Chromium tab: send a CDP command and get its result,
matching responses to requests by id while ignoring the event stream. Handy for
scripting a headless/remote browser without pulling in a big automation
framework.

    from cdp_lite_tools import CDP, connect

    cdp = connect("ws://127.0.0.1:9222/devtools/page/ABC")   # needs websocket-client
    cdp.command("Page.enable")
    cdp.navigate("https://example.com")
    title = cdp.evaluate("document.title")
    cdp.close()

The transport is injectable — pass anything with ``send(str)`` / ``recv() -> str``
— so the protocol logic is fully testable without a real browser.
"""
from __future__ import annotations

import json
from typing import Any, Protocol

__all__ = ["CDP", "connect", "Transport"]


class Transport(Protocol):
    def send(self, data: str) -> None: ...
    def recv(self) -> str: ...
    def close(self) -> None: ...


class CDP:
    def __init__(self, transport: Transport):
        self._t = transport
        self._id = 0

    def command(self, method: str, params: dict | None = None) -> dict:
        """Send a CDP command and return its ``result`` object. Raises on a
        protocol error. Events (messages without our id) are skipped."""
        self._id += 1
        mid = self._id
        self._t.send(json.dumps({"id": mid, "method": method, "params": params or {}}))
        while True:
            msg = json.loads(self._t.recv())
            if msg.get("id") != mid:
                continue                       # an event or a stale reply — ignore
            if "error" in msg:
                raise CDPError(method, msg["error"])
            return msg.get("result", {})

    # --- a couple of everyday conveniences ---
    def navigate(self, url: str) -> dict:
        self.command("Page.enable")
        return self.command("Page.navigate", {"url": url})

    def evaluate(self, expression: str, *, await_promise: bool = True) -> Any:
        """Run JS in the page and return the value (via Runtime.evaluate)."""
        res = self.command("Runtime.evaluate", {
            "expression": expression,
            "returnByValue": True,
            "awaitPromise": await_promise,
        })
        return (res.get("result") or {}).get("value")

    def close(self) -> None:
        try:
            self._t.close()
        except Exception:  # noqa: BLE001
            pass


class CDPError(RuntimeError):
    def __init__(self, method: str, error: dict):
        super().__init__(f"{method}: {error.get('message', error)}")
        self.error = error


def connect(ws_url: str, *, timeout: float = 15.0) -> CDP:
    """Open a real websocket to a DevTools endpoint. Requires the optional
    ``websocket-client`` package (imported lazily)."""
    from websocket import create_connection  # noqa: PLC0415
    ws = create_connection(ws_url, timeout=timeout, max_size=None, suppress_origin=True)
    return CDP(ws)
