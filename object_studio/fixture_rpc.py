"""Stdio test runner for verified desktop labs."""

import json
import math
import subprocess
import sys
from threading import Event
import time

from . import capture
from .recognition import assess


class Acquisition(Event):
    """A cancellation signal for the time spent acquiring a fixture element."""

    def __init__(self, timeout):
        super().__init__()
        if timeout is not None and (not finite(timeout) or timeout <= 0):
            raise ValueError("Fixture lookup timeout must be a positive number of seconds.")
        self.deadline = None if timeout is None else time.monotonic() + timeout

    def is_set(self):
        return super().is_set() or (self.deadline is not None and time.monotonic() >= self.deadline)

    def check(self):
        if self.is_set():
            raise TimeoutError("Fixture lookup timed out.")


def finite(value):
    return type(value) in (int, float) and abs(value) <= sys.float_info.max and math.isfinite(value)


def rectangle(value):
    if (not isinstance(value, (list, tuple)) or len(value) != 4
            or not all(map(finite, value)) or value[2] <= 0 or value[3] <= 0):
        raise ValueError("A region requires x, y, width and height with positive dimensions.")
    return value


def measured_region(value):
    if value is None:
        raise RuntimeError("The provider did not expose screen bounds for the fixture target.")
    return rectangle(value)


def contained(bounds, target):
    left, top, width, height = target
    x, y, w, h = measured_region(bounds)
    return left <= x and top <= y and x + w <= left + width and y + h <= top + height


def fixture_title(session, window):
    if not isinstance(window, str):
        raise ValueError("Invalid fixture window.")
    title = window + " · " + capture.SUFFIX[session.kind]
    if title not in session.titles:
        raise ValueError("The target must belong to the launched fixture.")
    return title


def scoped_title(session, window, name=None, contains=False):
    title = fixture_title(session, window)
    if type(contains) is not bool or (contains and name is None):
        raise ValueError("Use contains=True with a window name.")
    if name is None:
        return title
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Expected a nonempty fixture window name.")
    suffix = " · " + capture.SUFFIX[session.kind]
    matches = [candidate for candidate in session.titles
               if (name in candidate if contains else name in (candidate, candidate[:-len(suffix)]))]
    if len(matches) != 1:
        raise ValueError("The supplied window name did not match exactly one fixture window.")
    if matches[0] != title:
        raise ValueError("The supplied window differs from the object's catalog window.")
    return title


def window_operation(session, title, operation, region, deadline):
    if session.process.poll() is not None:
        return False
    if not capture.session_windows(session).get(title):
        return False
    if region is not None and not contained(acquire(session, title, deadline)[2], region):
        if operation == "window_present":
            return False
        raise ValueError("The fixture window is outside the supplied screen region.")
    if operation == "window_present":
        return True
    if getattr(session, "independent", False):
        raise ValueError("Closing a window requires a managed fixture session.")
    if title == session.titles[0]:
        session.process.terminate()
        try:
            session.process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            raise TimeoutError("The managed fixture did not exit.")
    else:
        closer = getattr(capture.adapter(), "close_window", None)
        if closer is None:
            raise RuntimeError("Closing a secondary window is unavailable for this fixture provider.")
        closer(session, title)
    return True


def acquire(session, title, deadline):
    deadline.check()
    try:
        snapshot = capture.scan(session, title, deadline)
    except InterruptedError:
        deadline.check()
        raise
    deadline.check()
    return snapshot


def verify(session, title, record, request, region):
    single = request["operation"] == "expect"
    field = request.get("field")
    if single and not isinstance(field, str):
        raise ValueError("Provide the name of a readable fixture property.")
    expected = {field: request.get("expected")} if single else request.get("expected")
    seconds = request.get("seconds")
    tolerances = request.get("tolerances") or {}
    if (not isinstance(expected, dict) or not expected
            or not set(expected).issubset(capture.check_fields(record, extended=True))):
        raise ValueError("Provide expected values for supported fixture properties.")
    if not isinstance(tolerances, dict) or not set(tolerances).issubset(expected):
        raise ValueError("Numeric tolerances must name expected properties.")
    for name, tolerance in tolerances.items():
        if not finite(expected[name]) or not finite(tolerance) or tolerance < 0:
            raise ValueError("A tolerance requires a finite number and a non-negative margin.")
    if not finite(seconds) or not 0 < seconds <= 120:
        raise ValueError("Use a verification timeout from 0 to 120 seconds.")
    if "table_row" in expected:
        row = expected["table_row"]
        if (not isinstance(row, dict) or not row or not set(row).issubset(capture.table_columns(record["properties"]))
                or not all(isinstance(value, str) for value in row.values())):
            raise ValueError("Provide visible column names and expected text from a single row.")
    try:
        snapshot, observations = capture.wait_for_properties(
            session, title, record, expected, seconds, Event(), tolerances=tolerances,
            require_confirmed="applied_value" in expected)
    except capture.PropertyCheckTimeout as error:
        matched, observations = False, error.observation
    else:
        matched = True
        if region is not None:
            bounds, = (rect for row, rect, _ in snapshot[0] if row["locator"] == record["locator"])
            if not contained(bounds, region):
                raise ValueError("The fixture target moved outside the supplied screen region.")
    if single:
        return {"matched": matched, "expected": expected[field], "observed": observations.get(field)}
    return {"matched": matched, "expected": expected, "observed": observations}


def execute(session, request):
    if not isinstance(request, dict):
        raise ValueError("Invalid fixture request.")
    operation = request.get("operation")
    cancelled = Acquisition(request.get("timeout"))
    if operation == "scan":
        return [row for title, handle in capture.session_windows(session).items() if handle
                for row, _, _ in capture.scan(session, title, cancelled)[0]]
    if getattr(session, "independent", False) and operation in ("tab", "close_window", "move_window"):
        raise ValueError("This operation requires a managed session.")
    if operation == "tab":
        capture.open_fixture_tab(session, "Settings Window", request.get("path"), cancelled)
        return None
    if operation == "window_region":
        title = fixture_title(session, request.get("window"))
        return measured_region(acquire(session, title, cancelled)[2])
    if operation == "close_window":
        title = fixture_title(session, request.get("window"))
        closer = getattr(capture.adapter(), "close_window", None)
        if closer is None:
            raise RuntimeError("Closing a secondary window is unavailable for this fixture provider.")
        return closer(session, title)
    if operation == "move_window":
        title = fixture_title(session, request.get("window"))
        mover = getattr(capture.adapter(), "move_window", None)
        if mover is None:
            raise RuntimeError("Window movement is unavailable for this fixture provider.")
        x, y = request.get("x"), request.get("y")
        if any(type(value) is not int or not -(2 ** 31) <= value < 2 ** 31 for value in (x, y)):
            raise ValueError("Window coordinates must be whole, signed 32-bit screen coordinates.")
        return mover(session, title, x, y)
    if operation not in ("read", "text", "clear", "click", "select", "check", "uncheck", "value",
                         "increment", "decrement", "verify", "component_region", "expect", "expect_all",
                         "capabilities", "set_state", "open_tab", "expand", "collapse",
                         "window_present", "window_close"):
        raise ValueError("Unsupported fixture request.")
    locator = request.get("locator")
    if not isinstance(locator, dict) or locator.get("fixture") != session.kind:
        raise ValueError("The locator does not match the fixture.")
    title = scoped_title(session, locator.get("window"), request.get("window_name"), request.get("contains", False))
    region = request.get("region")
    if region is not None:
        region = rectangle(region)
    if operation in ("window_present", "window_close"):
        if locator.get("role") != "window":
            raise ValueError("This operation requires a fixture window object.")
        return window_operation(session, title, operation, region, cancelled)
    if not isinstance(locator.get("tab"), str):
        raise ValueError("The locator needs a fixture tab path.")
    try:
        snapshot, record = capture.acquire_component(session, title, {
            "fixture": session.kind, "window": locator["window"], "tab": locator["tab"], "locator": locator
        }, cancelled, navigate=region is None)
    except InterruptedError:
        cancelled.check()
        raise
    cancelled.check()
    bounds = next(rect for row, rect, _ in snapshot[0] if row is record)
    if record["availability"] != "observed" or record["properties"].get("visible", {}).get("value") is not True:
        raise ValueError("The fixture target is not visible.")
    if region is not None and not contained(bounds, region):
        raise ValueError("The fixture target is outside the supplied screen region.")
    if operation == "component_region":
        return measured_region(bounds)
    if operation == "read":
        if "read" not in capture.available_actions(session, record):
            raise ValueError("No readable property is currently available.")
        return record
    if operation in ("expect", "expect_all"):
        return verify(session, title, record, request, region)
    if operation == "capabilities":
        return {"operations": capture.available_actions(session, record),
                "checks": capture.check_fields(record, extended=True),
                "source": record["source"], "identity": assess(record)._asdict()}
    if operation == "set_state":
        desired = request.get("value")
        selected = record["properties"].get("selected", {})
        role = record["role"]
        if type(desired) is not bool or role not in ("checkbox", "radio", "toggle"):
            raise ValueError("A checkbox, radio or switch requires a Boolean state.")
        if selected.get("status") != "supported" or type(selected.get("value")) is not bool:
            raise ValueError("The fixture does not expose the current Boolean state.")
        if selected["value"] is desired:
            return None
        if role == "radio" and not desired:
            raise ValueError("Select another radio in the group to clear this radio.")
        operation = ("check" if desired else "uncheck") if role == "checkbox" else "click"
        request = dict(request, value="")
    value = request.get("value", "")
    if not isinstance(value, str):
        raise ValueError("The fixture value must be text.")
    cancelled.check()
    result = capture.perform_action(session, record, operation, value, Event(), snapshot=snapshot)
    if operation == "verify":
        return next(row["properties"]["applied_value"]["value"]
                    for row, _, _ in result[0] if row["locator"] == locator)
    return None


def send(response):
    print(json.dumps(response, ensure_ascii=True), flush=True)


def main():
    existing = len(sys.argv) == 4 and sys.argv[2] == "--lab-pid"
    if (not existing and len(sys.argv) != 2) or sys.argv[1] not in ("qt", "swing", "javafx"):
        return 2
    session = None
    try:
        if existing:
            from .fixture_registry import IndependentLab
            session = IndependentLab(sys.argv[1], int(sys.argv[3]))
        else:
            session = capture.FixtureSession(sys.argv[1], quiet=True)
        deadline = time.monotonic() + 12
        while not capture.session_windows(session).get(session.titles[0]):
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
