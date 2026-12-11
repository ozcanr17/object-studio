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

    def read(self, component):
        return self._request("read", component)

    def read_property(self, component, name):
        prop = self.read(component)["properties"].get(name, {})
        if prop.get("status") != "supported":
            raise ValueError("Fixture property unavailable: " + name)
        return prop["value"]

    def cell(self, component, row, column):
        for cell in self.read_property(component, "cells"):
            if (cell["row"], cell["column"]) == (row, column):
                return cell["label"]
        raise ValueError("Fixture cell unavailable (coordinates are zero-based).")

    def set_text(self, component, text):
        self._request("text", component, value=text)

    def clear(self, component):
        self._request("clear", component)

    def click(self, component):
        self._request("click", component)

    def select(self, component, option):
        self._request("select", component, value=option)

    def set_checked(self, component, checked):
        if not isinstance(checked, bool):
            raise ValueError("Use True or False for checked.")
        self._request("check" if checked else "uncheck", component)

    def set_value(self, component, value):
        self._request("value", component, value=value if isinstance(value, string_types) else str(value))
