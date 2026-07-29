import json, pytest
from cdp_lite_tools import CDP, CDPError

class Fake:
    """Queues replies; can also emit events that must be skipped."""
    def __init__(self, replies): self.sent = []; self.replies = list(replies); self.closed = False
    def send(self, data): self.sent.append(json.loads(data))
    def recv(self): return json.dumps(self.replies.pop(0))
    def close(self): self.closed = True

def test_command_matches_id():
    last_id = {"v": None}
    f = Fake([])
    def recv():
        rid = f.sent[-1]["id"]; last_id["v"] = rid
        return json.dumps({"id": rid, "result": {"ok": True}})
    f.recv = recv
    cdp = CDP(f)
    assert cdp.command("Page.enable") == {"ok": True}
    assert f.sent[0]["method"] == "Page.enable"

def test_skips_events_before_reply():
    f = Fake([{"method": "Some.event", "params": {}},          # event, wrong shape
              {"id": 1, "result": {"done": True}}])
    assert CDP(f).command("X") == {"done": True}

def test_error_raises():
    f = Fake([{"id": 1, "error": {"message": "bad"}}])
    with pytest.raises(CDPError):
        CDP(f).command("X")

def test_evaluate_unwraps_value():
    f = Fake([{"id": 1, "result": {"result": {"value": 42}}}])
    assert CDP(f).evaluate("1+41") == 42

def test_close_delegates():
    f = Fake([]); CDP(f).close(); assert f.closed
