"""Run: python example.py  (uses a fake transport, no browser needed)"""
import json
from cdp_lite_tools import CDP

class FakeTransport:
    """Echoes canned results + injects a stray event to prove it's skipped."""
    def __init__(self): self.sent = []
    def send(self, data): self.sent.append(json.loads(data))
    def recv(self):
        req = self.sent[-1]
        if req["method"] == "Runtime.evaluate":
            body = {"id": req["id"], "result": {"result": {"value": "Example Domain"}}}
        else:
            body = {"id": req["id"], "result": {}}
        # pretend an event arrived first; command() must ignore it
        self._pending = body
        return json.dumps({"method": "Page.loadEventFired", "params": {}})
    def close(self): pass

t = FakeTransport()
cdp = CDP(t)
# patch recv to first yield the event, then the real reply
seq = []
orig = t.recv
def recv():
    if not seq:
        seq.append(1); orig(); return json.dumps({"method": "X", "params": {}})
    return json.dumps(t._pending)
t.recv = recv
print("title =", cdp.evaluate("document.title"))
