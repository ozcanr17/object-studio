import base64
import ctypes
from ctypes import wintypes
import json
import os
from pathlib import Path
import subprocess
import sys


user32 = ctypes.WinDLL("user32", use_last_error=True)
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


def owner(handle):
    value = wintypes.DWORD(0)
    user32.GetWindowThreadProcessId(handle, ctypes.byref(value))
    return value.value


def windows(session):
    session.check()
    result = {}

    @enumproc
    def collect(handle, parameter):
        if owner(handle) == session.pid and user32.IsWindowVisible(handle):
            title = ctypes.create_unicode_buffer(260)
            user32.GetWindowTextW(handle, title, len(title))
            if title.value in session.titles:
                if title.value in result:
                    result[title.value] = None
                else:
                    result[title.value] = handle
        return True

    user32.EnumWindows(collect, 0)
    return result


def point():
    cursor = wintypes.POINT()
    user32.GetCursorPos(ctypes.byref(cursor))
    return (cursor.x, cursor.y), bool(user32.GetAsyncKeyState(1) & 0x8000)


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
        return bool(user32.SetForegroundWindow(handle))
    return False


def scan_process(args, request, cancelled):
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
                raise TimeoutError("Accessibility scan timed out.")
        finally:
            if process.poll() is None:
                process.kill()
                process.communicate()
    if process.returncode:
        raise RuntimeError(stderr.decode("utf-8", "replace").strip() or "Accessibility scan failed.")
    rows = json.loads(stdout.decode("utf-8-sig"))
    if len(rows) < 2:
        raise RuntimeError("The backend did not expose a fixture accessibility tree.")
    return rows


def snapshot(session, title, cancelled):
    handle = windows(session).get(title)
    if not handle or owner(handle) != session.pid:
        raise RuntimeError("Fixture window is closed, unavailable or ambiguous.")
    request = {"pid": session.pid, "hwnd": handle}
    if session.kind == "swing":
        request["dll"] = str(session.java.resolve().with_name("WindowsAccessBridge-64.dll"))
        args = [sys._base_executable, "-m", "object_studio.platforms.jab"]
        source = "real · Windows Java Access Bridge"
    else:
        command = Path(__file__).with_name("uia.ps1").read_text(encoding="utf-8")
        encoded = base64.b64encode(command.encode("utf-16le")).decode("ascii")
        system_root = os.environ.get("SystemRoot", r"C:\Windows")
        host = Path(system_root) / "System32/WindowsPowerShell/v1.0/powershell.exe"
        args = [str(host), "-NoLogo", "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded]
        source = "real · Windows UI Automation"
    return scan_process(args, request, cancelled), source
