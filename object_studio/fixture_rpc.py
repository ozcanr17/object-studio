"""Stdio test runner for the bundled, harness-owned Qt and Swing fixtures."""

import json
import sys
from threading import Event
import time

from . import capture


def execute(session, request):
    if not isinstance(request, dict):
        raise ValueError("Invalid fixture request.")
    operation = request.get("operation")
    cancelled = Event()
    if operation == "scan":
        return [row for title, handle in capture.adapter().windows(session).items() if handle
                for row, _, _ in capture.scan(session, title, cancelled)[0]]
    if operation == "tab":
        capture.open_fixture_tab(session, "Settings Window", request.get("path"), cancelled)
        return None
    if operation not in ("read", "text", "clear", "click", "select", "check", "uncheck", "value"):
        raise ValueError("Unsupported fixture request.")
    locator = request.get("locator")
    if not isinstance(locator, dict) or locator.get("fixture") != session.kind:
        raise ValueError("The locator does not match the fixture.")
    window = locator.get("window")
    if not isinstance(window, str):
        raise ValueError("Invalid fixture window.")
    title = window + " · " + capture.SUFFIX[session.kind]
    if title not in session.titles:
        raise ValueError("The target must belong to the launched fixture.")
    rows, _, _, _ = capture.scan(session, title, cancelled)
    matches = [row for row, _, _ in rows if row["locator"] == locator]
    if len(matches) != 1:
        raise ValueError("Fixture locator is missing or ambiguous.")
    if operation == "read":
        if "read" not in capture.available_actions(session, matches[0]):
            raise ValueError("No readable property is currently available.")
        return matches[0]
    value = request.get("value", "")
    if not isinstance(value, str):
        raise ValueError("The fixture value must be text.")
    capture.perform_action(session, matches[0], operation, value, cancelled, snapshot=(rows,))
    return None


def send(response):
    print(json.dumps(response, ensure_ascii=True), flush=True)


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("qt", "swing"):
        return 2
    session = None
    try:
        session = capture.FixtureSession(sys.argv[1], quiet=True)
        deadline = time.monotonic() + 12
        platform = capture.adapter()
        while not platform.windows(session).get(session.titles[0]):
            if time.monotonic() >= deadline:
                raise RuntimeError("Fixture window did not appear.")
            time.sleep(0.05)
        send({"ok": True})
        for line in sys.stdin:
            try:
                result = execute(session, json.loads(line))
                send({"ok": True, "result": result})
            except (RuntimeError, ValueError, OSError) as error:
                send({"ok": False, "error": str(error)})
    except (RuntimeError, ValueError, OSError) as error:
        send({"ok": False, "error": str(error)})
        return 1
    finally:
        if session is not None:
            session.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
