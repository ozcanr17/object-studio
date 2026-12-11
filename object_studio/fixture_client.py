"""Python 2.7 and Jython client for the Object Studio fixture test runner."""

import json
import os
import subprocess

try:
    string_types = (basestring,)
except NameError:
    string_types = (str,)


class Fixture(object):
    def __init__(self, checkout, kind, python_executable=None):
        if kind not in ("qt", "swing"):
            raise ValueError("Use the bundled 'qt' or 'swing' fixture.")
        self.checkout = os.path.abspath(checkout)
        self.kind = kind
        interpreter = ("Scripts/python.exe" if os.name == "nt" or os.path.isdir(
            os.path.join(self.checkout, ".venv", "Scripts")) else "bin/python")
        local = os.path.join(self.checkout, ".venv", interpreter)
        self.python_executable = python_executable or os.environ.get("OBJECT_STUDIO_PYTHON") or local
        self.process = None

    def __enter__(self):
        cwd = self.checkout
        self.process = subprocess.Popen(
            [self.python_executable, "-u", "-m", "object_studio.fixture_rpc", self.kind],
            cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        try:
            self._response()
        except Exception:
            self.__exit__(None, None, None)
            raise
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        if self.process is not None:
            try:
                self.process.stdin.close()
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
            request["locator"] = component["locator"]
        self.process.stdin.write((json.dumps(request, ensure_ascii=True) + "\n").encode("ascii"))
        self.process.stdin.flush()
        return self._response()

    def components(self):
        return self._request("scan")

    def open_tab(self, path):
        self._request("tab", path=path)

    def operate(self, component, operation, value="", region=None, timeout=None):
        """Use an exported fixture locator, with a pre-action bounds and time guard."""
        if operation not in ("read", "text", "clear", "click", "select", "check", "uncheck", "value"):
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

    def set_text(self, component, text, region=None, timeout=None):
        self.operate(component, "text", text, region, timeout)

    def clear(self, component, region=None, timeout=None):
        self.operate(component, "clear", region=region, timeout=timeout)

    def click(self, component, region=None, timeout=None):
        self.operate(component, "click", region=region, timeout=timeout)

    def select(self, component, option, region=None, timeout=None):
        self.operate(component, "select", option, region, timeout)

    def set_checked(self, component, checked, region=None, timeout=None):
        if not isinstance(checked, bool):
            raise ValueError("Use True or False for checked.")
        self.operate(component, "check" if checked else "uncheck", region=region, timeout=timeout)

    def set_value(self, component, value, region=None, timeout=None):
        self.operate(component, "value", value, region, timeout)
