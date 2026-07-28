# cdp-lite-tools

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)


A **minimal Chrome DevTools Protocol client** over a websocket. Just enough to drive a Chromium tab: send a CDP command and get its result, matching responses to requests by id while ignoring the event stream. Script a headless/remote browser without a heavy automation framework.

## Usage

```python
from cdp_lite_tools import connect

cdp = connect("ws://127.0.0.1:9222/devtools/page/ABC")   # needs websocket-client
cdp.command("Page.enable")
cdp.navigate("https://example.com")
title = cdp.evaluate("document.title")
cdp.close()
```

The transport is **injectable** — pass anything with `send(str)` / `recv() -> str` — so the protocol logic is fully testable without a real browser:

```python
from cdp_lite_tools import CDP
cdp = CDP(my_fake_transport)
```

Protocol errors raise `CDPError`; events (messages without your request id) are skipped automatically.

## License
MIT — see [LICENSE](LICENSE).
