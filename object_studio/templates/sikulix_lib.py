# Object Studio writes this file once. Keep project defaults and custom functions here.

import os

from fixture_client import Fixture

generated = __import__(PROJECT_NAME + "_lib_gen")

DEFAULT_WINDOW = "Settings Window"
DEFAULT_POSITION = None  # Optional (x, y) for the fixture window on Windows.
DEFAULT_TIMEOUT = 5.0


def open_fixture(kind, checkout=None, python_executable=None):
    """Return the local fixture context manager. Use with to close both windows."""
    root = checkout or os.environ.get("OBJECT_STUDIO_CHECKOUT")
    if not root:
        raise RuntimeError("Launch the IDE with tools/sikulix.ps1 or set OBJECT_STUDIO_CHECKOUT.")
    return Fixture(root, kind, python_executable)


def window_region(session, window=None, exact=True, timeout=DEFAULT_TIMEOUT):
    name = generated.resolve_window(session, window or DEFAULT_WINDOW, exact)
    return session.window_region(name, timeout=timeout)


def position_window(session, x=None, y=None, window=None, exact=True):
    name = generated.resolve_window(session, window or DEFAULT_WINDOW, exact)
    if x is None and y is None and DEFAULT_POSITION is not None:
        x, y = DEFAULT_POSITION
    if (x is None) != (y is None):
        raise ValueError("Provide both x and y.")
    if x is not None:
        session.move_window(name, x, y)
    return session.window_region(name, timeout=DEFAULT_TIMEOUT)


def open_fixture_window(session, window=None, exact=True):
    name = generated.resolve_window(session, window or DEFAULT_WINDOW, exact)
    if name == "Secondary Window":
        session.open_tab("General")
        launchers = [item for item in session.components()
                     if (item["window"], item["tab"], item["label"], item["role"], item["availability"])
                     == ("Settings Window", "General", "Open Secondary Window", "button", "observed")]
        if len(launchers) != 1:
            raise ValueError("Fixture secondary-window button is unavailable or ambiguous.")
        session.operate(launchers[0], "click", timeout=DEFAULT_TIMEOUT)
    return session.window_region(name, timeout=DEFAULT_TIMEOUT)


def close_fixture_window(session, window=None, exact=True):
    name = generated.resolve_window(session, window or DEFAULT_WINDOW, exact)
    if name == "Settings Window":
        session.__exit__(None, None, None)
    else:
        session.close_window(name)


def prepare_component(session, alias):
    """Open the exported tab before the demo. Add preparation here if needed."""
    locator = generated.selector(alias)["locator"]
    if locator["tab"]:
        session.open_tab(locator["tab"])


def before_demo(session):
    if DEFAULT_POSITION is not None:
        position_window(session)
