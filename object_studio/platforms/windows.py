import ctypes
from ctypes import wintypes
import json
import os
from pathlib import Path
from queue import Empty, Queue
import subprocess
import sys
from threading import Lock, Thread
import time


user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
kernel32.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
kernel32.OpenProcess.restype = wintypes.HANDLE
kernel32.CloseHandle.argtypes = (wintypes.HANDLE,)
kernel32.LocalFree.argtypes = (ctypes.c_void_p,)
kernel32.LocalFree.restype = ctypes.c_void_p
kernel32.GetProcessTimes.argtypes = (wintypes.HANDLE,) + (ctypes.POINTER(wintypes.FILETIME),) * 4
kernel32.WaitForSingleObject.argtypes = (wintypes.HANDLE, wintypes.DWORD)
kernel32.WaitForSingleObject.restype = wintypes.DWORD
kernel32.ProcessIdToSessionId.argtypes = (wintypes.DWORD, ctypes.POINTER(wintypes.DWORD))
enumproc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
user32.EnumWindows.argtypes = (enumproc, wintypes.LPARAM)
user32.GetWindowThreadProcessId.argtypes = (wintypes.HWND, ctypes.POINTER(wintypes.DWORD))
user32.GetWindowTextW.argtypes = (wintypes.HWND, wintypes.LPWSTR, ctypes.c_int)
user32.IsWindowVisible.argtypes = (wintypes.HWND,)
user32.GetForegroundWindow.restype = wintypes.HWND
user32.WindowFromPoint.argtypes = (wintypes.POINT,)
user32.WindowFromPoint.restype = wintypes.HWND
user32.GetAncestor.argtypes = (wintypes.HWND, wintypes.UINT)
user32.GetAncestor.restype = wintypes.HWND
user32.GetAsyncKeyState.argtypes = (ctypes.c_int,)
user32.GetAsyncKeyState.restype = ctypes.c_short
user32.SetForegroundWindow.argtypes = (wintypes.HWND,)
user32.IsIconic.argtypes = (wintypes.HWND,)
user32.ShowWindowAsync.argtypes = (wintypes.HWND, ctypes.c_int)
user32.SetWindowPos.argtypes = (wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int,
                               ctypes.c_int, ctypes.c_int, wintypes.UINT)
user32.PostMessageW.argtypes = (wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
thread_dpi_context = getattr(user32, "SetThreadDpiAwarenessContext", None)
if thread_dpi_context is not None:
    thread_dpi_context.argtypes = (ctypes.c_void_p,)
    thread_dpi_context.restype = ctypes.c_void_p


def process_launch(pid):
    """Read launch arguments for a single candidate in the current session."""
    if type(pid) is not int or pid <= 0:
        raise ValueError("Invalid window process.")
    system_root = os.environ.get("SystemRoot", r"C:\Windows")
    host = Path(system_root) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    command = ("[Console]::OutputEncoding = [Text.Encoding]::UTF8; "
               "Get-CimInstance Win32_Process -Filter 'ProcessId = {}' -ErrorAction Stop | "
               "Select-Object ExecutablePath,CommandLine | ConvertTo-Json -Compress".format(pid))
    try:
        raw = subprocess.check_output([str(host), "-NoLogo", "-NoProfile", "-NonInteractive", "-Command", command],
                                      stderr=subprocess.DEVNULL, timeout=4,
                                      creationflags=subprocess.CREATE_NO_WINDOW)
        info = json.loads(raw.decode("utf-8-sig"))
        path, line = info["ExecutablePath"], info["CommandLine"]
        if not path or not line:
            raise ValueError("Missing launch information.")
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        raise RuntimeError("Cannot verify the window process. Use the same Windows desktop and access level.")
    parse = ctypes.WinDLL("shell32", use_last_error=True).CommandLineToArgvW
    parse.argtypes = (wintypes.LPCWSTR, ctypes.POINTER(ctypes.c_int))
    parse.restype = ctypes.POINTER(wintypes.LPWSTR)
    argc = ctypes.c_int()
    args = parse(line, ctypes.byref(argc))
    if not args:
        raise RuntimeError("Cannot read the window process arguments.")
    try:
        return Path(path).resolve(), [args[i] for i in range(argc.value)]
    finally:
        kernel32.LocalFree(ctypes.cast(args, ctypes.c_void_p))


def process_identity(pid):
    current, target = wintypes.DWORD(0), wintypes.DWORD(0)
    if (not kernel32.ProcessIdToSessionId(os.getpid(), ctypes.byref(current))
            or not kernel32.ProcessIdToSessionId(pid, ctypes.byref(target)) or current.value != target.value):
        return None
    handle = kernel32.OpenProcess(0x101000, False, pid)  # SYNCHRONIZE | QUERY_LIMITED_INFORMATION
    if not handle:
        return None
    try:
        created, exited, kernel, user = (wintypes.FILETIME() for _ in range(4))
        if (kernel32.WaitForSingleObject(handle, 0) == 258
                and kernel32.GetProcessTimes(handle, ctypes.byref(created), ctypes.byref(exited),
                                             ctypes.byref(kernel), ctypes.byref(user))):
            return (created.dwHighDateTime << 32) | created.dwLowDateTime
        return None
    finally:
        kernel32.CloseHandle(handle)


def owner(handle):
    value = wintypes.DWORD(0)
    user32.GetWindowThreadProcessId(handle, ctypes.byref(value))
    return value.value


def window_title(handle):
    title = ctypes.create_unicode_buffer(260)
    user32.GetWindowTextW(handle, title, len(title))
    return title.value


def windows(session):
    session.check()
    result = {}

    @enumproc
    def collect(handle, parameter):
        if owner(handle) == session.pid and user32.IsWindowVisible(handle):
            title = window_title(handle)
            if title in session.titles:
                result[title] = None if title in result else handle
        return True

    user32.EnumWindows(collect, 0)
    return result


def point():
    cursor = wintypes.POINT()
    user32.GetCursorPos(ctypes.byref(cursor))
    return (cursor.x, cursor.y), bool(user32.GetAsyncKeyState(1) & 0x8000)


def escape_pressed():
    return bool(user32.GetAsyncKeyState(0x1B) & 0x8001)


def clicked_window(position):
    handle = user32.GetAncestor(user32.WindowFromPoint(wintypes.POINT(*position)), 2)
    return owner(handle), handle


def pick_scope(session, position=None):
    allowed = {handle: title for title, handle in windows(session).items() if handle}
    foreground = user32.GetForegroundWindow()
    if position is None:
        return allowed.get(foreground), foreground
    handle = user32.GetAncestor(user32.WindowFromPoint(wintypes.POINT(*position)), 2)
    return allowed.get(handle) if foreground in allowed else None, foreground


def show_window(session, title):
    handle = windows(session).get(title)
    if handle and owner(handle) == session.pid:
        if user32.IsIconic(handle):
            user32.ShowWindowAsync(handle, 9)
        return user32.GetForegroundWindow() == handle or bool(user32.SetForegroundWindow(handle))
    return False


def fixture_handle(session, title):
    handle = windows(session).get(title)
    if not handle or owner(handle) != session.pid:
        raise RuntimeError("Fixture window is closed, unavailable or ambiguous.")
    return handle


def move_window(session, title, x, y):
    """Move only a verified harness-owned top-level window in desktop coordinates."""
    handle = fixture_handle(session, title)
    previous = thread_dpi_context(ctypes.c_void_p(-4)) if thread_dpi_context is not None else None
    try:
        # SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE
        if not user32.SetWindowPos(handle, None, x, y, 0, 0, 0x15):
            raise ctypes.WinError(ctypes.get_last_error())
    finally:
        if previous:
            thread_dpi_context(previous)


def position_highlight(handle, x, y, width, height):
    if owner(handle) != os.getpid():
        raise RuntimeError("Geçersiz Object Studio vurgu penceresi.")
    previous = thread_dpi_context(ctypes.c_void_p(-4)) if thread_dpi_context is not None else None
    try:
        if not user32.SetWindowPos(handle, ctypes.c_void_p(-1), x, y, width, height, 0x210):
            raise ctypes.WinError(ctypes.get_last_error())
    finally:
        if previous:
            thread_dpi_context(previous)


def close_window(session, title):
    """Request close on a secondary window and wait for the fixture to hide it."""
    if title == session.titles[0]:
        raise ValueError("Use the fixture session to close its primary window.")
    handle = fixture_handle(session, title)
    if not user32.PostMessageW(handle, 0x0010, 0, 0):  # WM_CLOSE
        raise ctypes.WinError(ctypes.get_last_error())
    deadline = time.monotonic() + 3
    while time.monotonic() < deadline:
        if title not in windows(session):
            return
        time.sleep(0.025)
    raise TimeoutError("The fixture did not close its secondary window.")


def scan_process(args, request, cancelled):
    is_operation = bool(request.get("action"))
    request = (json.dumps(request) + "\n").encode("ascii")
    with subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          creationflags=subprocess.CREATE_NO_WINDOW) as process:
        try:
            for _ in range(160):
                if cancelled.is_set():
                    raise InterruptedError("Capture canceled.")
                try:
                    stdout, stderr = process.communicate(request, timeout=0.1)
                    break
                except subprocess.TimeoutExpired:
                    request = None
            else:
                if is_operation:
                    raise TimeoutError("The operation timed out. Read the current value before retrying.")
                raise TimeoutError("Accessibility scan timed out.")
        finally:
            if process.poll() is None:
                process.kill()
                process.communicate()
    if process.returncode:
        raise RuntimeError(stderr.decode("utf-8", "replace").strip() or "Accessibility scan failed.")
    rows = json.loads(stdout.decode("utf-8-sig"))
    return rows


class UIAReader:
    """One serialized, cancellable UIA helper per fixture. Never reuse a snapshot."""

    def __init__(self):
        self.lock = Lock()
        self.process = None
        self.closed = False

    def _start(self):
        system_root = os.environ.get("SystemRoot", r"C:\Windows")
        host = Path(system_root) / "System32/WindowsPowerShell/v1.0/powershell.exe"
        env = dict(os.environ, OBJECT_STUDIO_UIA_HELPER=str(Path(__file__).with_name("uia.ps1").resolve()))
        command = "& ([ScriptBlock]::Create([IO.File]::ReadAllText($env:OBJECT_STUDIO_UIA_HELPER)))"
        args = [str(host), "-NoLogo", "-NoProfile", "-NonInteractive", "-Command", command]
        self.process = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW, env=env)
        self.responses = Queue()
        self.reader = Thread(target=self._read_lines, daemon=True)
        self.reader.start()

    def _read_lines(self):
        try:
            for line in self.process.stdout:
                self.responses.put(line)
        finally:
            self.responses.put(b"")

    def _stop(self):
        if self.process is not None:
            if self.process.poll() is None:
                self.process.kill()
            self.process.wait()
            self.reader.join()
            self.process.stdout.close()
            self.process.stdin.close()
            self.process = None

    def close(self):
        self.closed = True
        with self.lock:
            self._stop()

    def request(self, session, title, cancelled, operation=None):
        deadline = time.monotonic() + 16

        def check():
            if self.closed or cancelled.is_set():
                raise InterruptedError("Capture canceled.")
            if time.monotonic() >= deadline:
                if operation:
                    raise TimeoutError("The operation timed out. Read the current value before retrying.")
                raise TimeoutError("Accessibility scan timed out.")

        while not self.lock.acquire(timeout=0.05):
            check()
        try:
            check()
            request = {"pid": session.pid, "hwnd": fixture_handle(session, title),
                       "allow_window_geometry": bool(getattr(session, "independent", False)
                                                     and session.kind == "javafx")}
            if operation:
                request.update(operation)
            if self.process is None or self.process.poll() is not None:
                self._stop()
                self._start()
            self.process.stdin.write((json.dumps(request) + "\n").encode("ascii"))
            self.process.stdin.flush()
            while True:
                check()
                try:
                    response = self.responses.get(timeout=0.05)
                    break
                except Empty:
                    continue
            check()
            if not response:
                raise RuntimeError("UI Automation helper exited before returning a snapshot.")
            rows = json.loads(response.decode("utf-8-sig"))
            if isinstance(rows, dict) and "error" in rows:
                raise RuntimeError(rows["error"])
            if operation:
                if rows != {"ok": True}:
                    raise RuntimeError("The provider did not acknowledge the operation.")
            elif not isinstance(rows, list) or not rows:
                raise RuntimeError("The backend did not expose a fixture accessibility tree.")
            else:
                rows[0]["window_id"] = request["hwnd"]
            return rows
        except BaseException:
            # A late reply after cancellation must never satisfy the next request.
            self._stop()
            raise
        finally:
            self.lock.release()


def java_request(session, title, cancelled, operation=None):
    request = {"pid": session.pid, "hwnd": fixture_handle(session, title),
               "dll": str(session.java.resolve().with_name("WindowsAccessBridge-64.dll"))}
    if operation:
        request.update(operation)
    return scan_process([sys._base_executable, "-m", "object_studio.platforms.jab"], request, cancelled)


def snapshot(session, title, cancelled):
    if session.kind in ("swing", "awt") or getattr(session, "java_bridge", False):
        rows = java_request(session, title, cancelled)
        if not isinstance(rows, list) or not rows:
            raise RuntimeError("The backend did not expose a fixture accessibility tree.")
        rows[0]["window_id"] = fixture_handle(session, title)
        return rows, "real · Windows Java Access Bridge"
    reader = vars(session).setdefault("uia_reader", UIAReader())
    return reader.request(session, title, cancelled), "real · Windows UI Automation"


def lab_actions(record, defaults):
    if record.get("ambiguous") or record["availability"] != "observed":
        return ()
    actions = ("read",) if "read" in defaults else ()
    props = record["properties"]
    observation = record.get("observation", {})
    address = observation.get("address", {})
    native = observation.get("provider_properties", {})
    visible = props.get("visible", {}).get("value")
    within_window = record["fixture"] == "javafx" and native.get("WithinFixtureWindow", {}).get("value") is True
    if props.get("enabled", {}).get("value") is not True or not (
            visible is True or (visible is None and within_window)):
        return actions
    role = record["role"]
    selected = props.get("selected", {}).get("status") == "supported"
    editable = props.get("read_only", {}).get("value") is False
    if record["source"] == "real · Windows Java Access Bridge" and address.get("native_signature"):
        # AWT TextComponent exposes AccessibleText but lacks the Swing editor
        # implementation required by Java Access Bridge's setTextContents.
        if record["fixture"] != "awt" and role == "textbox" and editable and native.get("text", {}).get("value"):
            actions += ("text", "clear")
        if role in ("button", "radio", "checkbox", "toggle") and native.get("activation", {}).get("value"):
            actions += ("click",)
            if role in ("checkbox", "toggle") and selected:
                actions += ("check", "uncheck")
    if record["source"] == "real · Windows UI Automation" and address.get("runtime_id"):
        patterns = set(native.get("SupportedPatterns", {}).get("value", []))
        if role == "textbox" and editable and "ValuePatternIdentifiers.Pattern" in patterns:
            actions += ("text", "clear")
        if role in ("slider", "spinbox") and editable and "RangeValuePatternIdentifiers.Pattern" in patterns:
            actions += ("value",)
        if role in ("checkbox", "toggle") and "TogglePatternIdentifiers.Pattern" in patterns:
            actions += ("click",)
            if selected:
                actions += ("check", "uncheck")
        if role == "button" and "InvokePatternIdentifiers.Pattern" in patterns:
            actions += ("click",)
        if role == "radio" and "SelectionItemPatternIdentifiers.Pattern" in patterns:
            actions += ("click",)
        if role in ("list", "combobox") and props.get("options", {}).get("value") and (
                "SelectionPatternIdentifiers.Pattern" in patterns):
            actions += ("select",)
    return actions


def lab_action(session, title, record, action, value, cancelled):
    from ..fixture_registry import IndependentLab
    if not isinstance(session, IndependentLab) or action not in lab_actions(record, ()):
        raise RuntimeError("This action is not exposed by the application.")
    if cancelled.is_set():
        raise InterruptedError("Capture canceled.")
    handle = fixture_handle(session, title)
    if user32.IsIconic(handle):
        raise RuntimeError("The control changed. Select it again.")
    observation = record["observation"]
    operation = {"action": action, "value": value, "address": observation["address"],
                 "role": observation["native_role"], "label": observation["label"]}
    if session.java_bridge:
        if java_request(session, title, cancelled, operation) != {"ok": True}:
            raise RuntimeError("The provider did not acknowledge the operation.")
    else:
        reader = vars(session).setdefault("uia_reader", UIAReader())
        reader.request(session, title, cancelled, operation)
