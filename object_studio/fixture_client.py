"""Python 2.7 and Jython client for the Object Studio fixture test runner."""

import errno
import json
import os
import subprocess

try:
    string_types = (basestring,)
except NameError:
    string_types = (str,)


class Fixture(object):
    def __init__(self, checkout, kind, python_executable=None, existing_pid=None, preloader=False):
        self.existing_pid = existing_pid
        if kind not in ("qt", "swing", "javafx"):
            raise ValueError("Choose a bundled Qt, Swing or JavaFX fixture.")
        if preloader and (kind != "javafx" or existing_pid is not None):
            raise ValueError("The preloader is available only at startup of the managed JavaFX lab.")
        self.checkout = os.path.abspath(checkout)
        self.kind = kind
        runtime = os.environ.get("OBJECT_STUDIO_RUNTIME_DIR") or os.path.join(self.checkout, ".runtime")
        windows = os.name == "nt"
        if os.name == "java":
            from java.lang import System
            windows = System.getProperty("os.name").lower().startswith("win")
        local = os.path.join(self.checkout, ".venv", "Scripts/python.exe" if windows else "bin/python")
        bundled = os.path.join(runtime, "python", "python.exe" if windows else "bin/python3")
        self.python_executable = (python_executable or os.environ.get("OBJECT_STUDIO_PYTHON")
                                  or (bundled if os.path.isfile(bundled) else local))
        self.use_linux_launcher = not windows and not (python_executable or os.environ.get("OBJECT_STUDIO_PYTHON"))
        self.environment = os.environ.copy()
        if preloader:
            self.environment["OBJECT_STUDIO_JAVAFX_PRELOADER"] = "1"
        if self.python_executable == bundled and not self.use_linux_launcher:
            self.environment["PYTHONPATH"] = os.path.join(runtime, "qt")
            self.environment["JAVA_HOME"] = os.path.join(runtime, "java")
            if not windows:
                x11 = os.path.join(runtime, "x11")
                inherited = self.environment.get("LD_LIBRARY_PATH")
                self.environment["LD_LIBRARY_PATH"] = os.pathsep.join([x11, inherited]) if inherited else x11
        self.process = None

    def __enter__(self):
        cwd = self.checkout
        command = (["bash", os.path.join(cwd, "start.sh"), "--fixture-rpc", self.kind]
                   if self.use_linux_launcher
                   else [self.python_executable, "-u", "-m", "object_studio.fixture_rpc", self.kind])
        if self.existing_pid is not None:
            command.extend(["--lab-pid", str(self.existing_pid)])
        self.process = subprocess.Popen(command, cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        env=self.environment)
        try:
            self._response()
        except Exception:
            self.__exit__(None, None, None)
            raise
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        if self.process is not None:
            try:
                try:
                    self.process.stdin.close()
                except IOError as error:
                    if error.errno != errno.EPIPE:
                        raise
                self.process.wait()
            finally:
                self.process.stdout.close()
                self.process = None

    def _response(self):
        line = self.process.stdout.readline()
        if not line:
            raise RuntimeError("The Object Studio fixture runner ended.")
        response = json.loads(line.decode("ascii"))
        if not response["ok"]:
            raise RuntimeError(response["error"])
        return response.get("result")

    def _request(self, operation, component=None, **parameters):
        if self.process is None:
            raise RuntimeError("Open the fixture with a 'with Fixture(...)' block.")
        request = dict(parameters, operation=operation)
        if component is not None:
            if component.get("ambiguous"):
                raise ValueError("Ambiguous fixture locator")
            if not component.get("locator"):
                raise ValueError("Missing locator. Export Core fields or All fields for live checks.")
            request["locator"] = component["locator"]
            if "_scope" in component:
                for key in ("window_name", "contains", "region"):
                    request[key] = component["_scope"][key]
        self.process.stdin.write((json.dumps(request, ensure_ascii=True) + "\n").encode("ascii"))
        self.process.stdin.flush()
        return self._response()

    def components(self):
        return self._request("scan")

    def scope(self, component, window_name=None, contains=False, region=None):
        """Copy a catalog object with explicit constraints for subsequent requests."""
        if region is not None and not isinstance(region, (tuple, list)):
            # SikuliX Region supports the same screen-coordinate convention.
            region = (region.getX(), region.getY(), region.getW(), region.getH())
        return dict(component, _scope=dict(window_name=window_name, contains=contains, region=region))

    def window_present(self, component, timeout=None):
        return self._request("window_present", component, timeout=timeout)

    def close_scoped_window(self, component, timeout=None):
        return self._request("window_close", component, timeout=timeout)

    def open_scoped_window(self, component, opener=None, seconds=5):
        """Use a test-supplied callback to open a closed window in this lab."""
        import time
        if not 0 < seconds <= 120:
            raise ValueError("Use an opening timeout from 0 to 120 seconds.")
        if self.window_present(component):
            return True
        if opener is None:
            return False
        opener()
        deadline = time.time() + seconds
        while time.time() < deadline:
            if self.window_present(component):
                return True
            time.sleep(0.1)
        return False

    def open_tab(self, path):
        self._request("tab", path=path)

    def operate(self, component, operation, value="", region=None, timeout=None):
        """Use an exported fixture locator, with a pre-action bounds and time guard."""
        if operation not in ("read", "text", "clear", "click", "select", "check", "uncheck", "value",
                             "increment", "decrement", "verify", "expand", "collapse"):
            raise ValueError("Unsupported fixture component operation.")
        if operation == "value" and not isinstance(value, string_types):
            value = str(value)
        return self._request(operation, component, value=value, region=region, timeout=timeout)

    def window_region(self, window, timeout=None):
        return tuple(self._request("window_region", window=window, timeout=timeout))

    def component_region(self, component, timeout=None):
        return tuple(self._request("component_region", component, timeout=timeout))

    def move_window(self, window, x, y):
        self._request("move_window", window=window, x=x, y=y)

    def close_window(self, window):
        self._request("close_window", window=window)

    def read(self, component, region=None, timeout=None):
        return self.operate(component, "read", region=region, timeout=timeout)

    def read_property(self, component, name, region=None, timeout=None):
        prop = self.read(component, region, timeout)["properties"].get(name, {})
        if prop.get("status") != "supported":
            raise ValueError("Fixture property unavailable: " + name)
        return prop["value"]

    def cell(self, component, row, column, region=None, timeout=None):
        for cell in self.read_property(component, "cells", region, timeout):
            if (cell["row"], cell["column"]) == (row, column):
                return cell["label"]
        raise ValueError("Fixture cell unavailable (coordinates are zero-based).")

    def capabilities(self, component, region=None, timeout=None):
        return self._request("capabilities", component, region=region, timeout=timeout)

    def set_text(self, component, text, region=None, timeout=None):
        self.operate(component, "text", text, region, timeout)

    def clear(self, component, region=None, timeout=None):
        self.operate(component, "clear", region=region, timeout=timeout)

    def click(self, component, region=None, timeout=None):
        self.operate(component, "click", region=region, timeout=timeout)

    def select(self, component, option, region=None, timeout=None):
        self.operate(component, "select", option, region, timeout)

    def expand(self, component, path, region=None, timeout=None):
        self.operate(component, "expand", path, region, timeout)

    def collapse(self, component, path, region=None, timeout=None):
        self.operate(component, "collapse", path, region, timeout)

    def expect(self, component, field, expected, seconds=2, region=None, timeout=None):
        return self._request("expect", component, field=field, expected=expected, seconds=seconds,
                             region=region, timeout=timeout)

    def assert_matches(self, component, field, expected, seconds=2, region=None, timeout=None):
        """Fail a test on a readable mismatch. Keep provider errors distinct."""
        if component.get("ambiguous"):
            raise ValueError("Ambiguous fixture locator")
        result = self.expect(component, field, expected, seconds, region, timeout)
        observation = result["observed"] or {}
        alias = component.get("alias") or component["locator"].get("accessible_name")
        if observation.get("status") != "supported" or "value" not in observation:
            raise RuntimeError("%r.%s unavailable after %ss" % (alias, field, seconds))
        actual = observation["value"]
        if not result["matched"]:
            raise AssertionError("%r.%s after %ss: expected %r, observed %r" % (
                alias, field, seconds, result["expected"], actual))
        return actual

    def expect_all(self, component, expected, seconds=2, tolerances=None, region=None, timeout=None):
        return self._request("expect_all", component, expected=expected, tolerances=tolerances,
                             seconds=seconds, region=region, timeout=timeout)

    def assert_all(self, component, expected, seconds=2, tolerances=None, region=None, timeout=None):
        """Require the expected properties to agree in the same live observation."""
        result = self.expect_all(component, expected, seconds, tolerances, region, timeout)
        observations = result["observed"]
        unavailable = [name for name in expected if observations.get(name, {}).get("status") != "supported"]
        alias = component.get("alias") or component["locator"].get("accessible_name")
        if unavailable:
            raise RuntimeError("%r unavailable after %ss: %s" % (alias, seconds, ", ".join(sorted(unavailable))))
        actual = {name: observations[name]["value"] for name in expected}
        if not result["matched"]:
            raise AssertionError("%r after %ss: expected %r, observed %r" % (alias, seconds, expected, actual))
        return actual

    def set_checked(self, component, checked, region=None, timeout=None):
        if not isinstance(checked, bool):
            raise ValueError("Use True or False for checked.")
        self._request("set_state", component, value=checked, region=region, timeout=timeout)

    def increment(self, component, region=None, timeout=None):
        self.operate(component, "increment", region=region, timeout=timeout)

    def decrement(self, component, region=None, timeout=None):
        self.operate(component, "decrement", region=region, timeout=timeout)

    def activate_tab(self, component, region=None, timeout=None):
        self._request("open_tab", component, region=region, timeout=timeout)

    def set_value(self, component, value, region=None, timeout=None):
        self.operate(component, "value", value, region, timeout)

    def get(self, component, property_name="value", region=None, timeout=None):
        return self.read_property(component, property_name, region, timeout)

    def set(self, component, value, region=None, timeout=None):
        role = component["role"]
        if role == "textbox":
            return self.set_text(component, value, region, timeout)
        if role in ("checkbox", "radio", "toggle"):
            return self.set_checked(component, value, region, timeout)
        if role in ("list", "combobox", "tree"):
            return self.select(component, value, region, timeout)
        if role in ("spinbox", "date", "slider"):
            return self.set_value(component, value, region, timeout)
        raise ValueError("No direct setter for this fixture component type.")

    def copy(self, component, region=None, timeout=None):
        """Read text to the test script for transport between fixture components."""
        if component["role"] in ("list", "combobox", "tree"):
            selected = self.get(component, "selection", region, timeout)
            if len(selected) != 1:
                raise ValueError("Select exactly one fixture option before copying.")
            return selected[0]
        value = self.get(component, region=region, timeout=timeout)
        if not isinstance(value, string_types):
            raise ValueError("The component did not provide a text value.")
        return value

    def paste(self, component, text, region=None, timeout=None):
        if not isinstance(text, string_types):
            raise ValueError("Paste requires text copied into the test script.")
        return self.set_text(component, text, region, timeout)

    def check(self, component, region=None, timeout=None):
        return self.set_checked(component, True, region, timeout)

    def uncheck(self, component, region=None, timeout=None):
        return self.set_checked(component, False, region, timeout)

    def verify_applied(self, component, seconds=5):
        """Return the confirmed value once the synthetic sample has committed the current draft."""
        return self.operate(component, "verify", str(seconds))

    def switch(self, tab_path):
        return self.open_tab(tab_path)
