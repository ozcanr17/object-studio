"""Discover explicitly launched synthetic fixtures in the local desktop session."""
import argparse
import json
import os
from pathlib import Path
import re
import signal
import socket
import socketserver
import stat
import struct
import sys
import tempfile
from threading import Event
import time

from . import capture


PREFIX = "object-studio-target-"
PROTOCOL = "object-studio-lab/1"
KINDS = ("qt", "javafx") + (("awt", "swing") if sys.platform.startswith("linux") else ())
DIRECT_KINDS = ("qt", "javafx", "swing", "awt")
MAX_REPLY = 32 * 1024 * 1024


def lab_titles(kind):
    suffix = capture.SUFFIX[kind]
    titles = ["Settings Window · " + suffix]
    if kind in ("qt", "swing"):
        titles.append("Secondary Window · " + suffix)
    return titles


def process_identity(pid, parent=None):
    """Match a live process creation time as well as its PID."""
    if type(pid) is not int or pid <= 0:
        return None
    if sys.platform.startswith("linux"):
        directory = Path("/proc") / str(pid)
        try:
            if directory.stat().st_uid == os.geteuid():
                info = (directory / "stat").read_text(encoding="utf-8").rsplit(") ", 1)[1].split()
                if info[0] not in ("Z", "X") and (parent is None or info[1] == str(parent)):
                    return info[19]
        except (OSError, UnicodeError, IndexError):
            pass
    elif os.name == "nt":
        from .platforms.windows import process_identity as windows_identity
        return windows_identity(pid)
    return None


def desktop():
    if sys.platform.startswith("linux"):
        display = os.environ.get("DISPLAY", "")
        local = re.fullmatch(r"(?:unix/?)?(:\d+)(?:\.0)?", display)
        return local.group(1) if local else display
    return "windows"


def valid_process(pid, identity, parent=None):
    return bool(identity and process_identity(pid, parent) == identity)


class RegisteredFixture:
    def __init__(self, directory, details):
        self.id = directory.name
        self.kind = details["kind"]
        self.pid = details["pid"]
        self.application_id = "object_studio.{}_playground".format(self.kind)
        self.titles = lab_titles(self.kind)
        self.display_title = self.titles[0]
        self.uses_fixture_model = details["model"] is True and self.kind == "javafx"
        self.action_path = directory / "action.req" if self.kind == "qt" or self.uses_fixture_model else None
        self.preloader = self.uses_fixture_model and details.get("preloader") is True
        model_file = "preloader.json" if self.preloader else "model.json"
        self.inspector_path = directory / model_file if self.action_path else None
        self.reader_socket = directory / "reader.sock" if sys.platform.startswith("linux") and not self.uses_fixture_model else None
        self.launcher_pid = details["launcher_pid"]
        self._launcher = (self.launcher_pid, details["launcher_identity"])
        self._child = (self.pid, details["identity"])
        self.process = self  # The UI reads process.poll() for both session types.

    def poll(self):
        return None if valid_process(*self._launcher) and valid_process(*self._child, parent=self.launcher_pid) else 1

    def check(self):
        if self.poll() is not None:
            raise RuntimeError("The selected fixture exited. Launch a new session.")

    def close(self):
        # The shell launcher owns the fixture's lifetime.
        reader = getattr(self, "uia_reader", None)
        if reader is not None:
            reader.close()
            self.uia_reader = None

    def atspi_request(self, method, *arguments, cancelled=None):
        self.check()
        data = bytearray()
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as channel:
            channel.settimeout(0.15)
            channel.connect(str(self.reader_socket))
            channel.sendall(json.dumps([method, arguments]).encode("ascii"))
            channel.shutdown(socket.SHUT_WR)
            # The private reader serializes calls. A window query can be queued
            # behind the last snapshot when switching from Live to Pick.
            deadline = time.monotonic() + 8
            while time.monotonic() < deadline:
                if cancelled is not None and cancelled.is_set():
                    raise InterruptedError("Capture canceled.")
                try:
                    chunk = channel.recv(65536)
                except socket.timeout:
                    continue
                if not chunk:
                    match, result = json.loads(data.decode("utf-8"))
                    if match:
                        return result
                    raise RuntimeError(result)
                data.extend(chunk)
                if len(data) > MAX_REPLY:
                    raise RuntimeError("The fixture reader response exceeded the scan limit.")
        raise TimeoutError("The fixture reader did not answer in time.")


def compatible_launcher(details):
    if "protocol" in details and details["protocol"] != PROTOCOL:
        return False
    return (details["root"] == str(capture.ROOT) or
            (sys.platform.startswith("linux") and details.get("protocol") == PROTOCOL))


def registered_targets():
    result = []
    roots = {Path(tempfile.gettempdir()).resolve()}
    if sys.platform.startswith("linux"):
        roots.add(Path("/tmp"))
    directories = {directory for root in roots for directory in root.glob(PREFIX + "*")}
    for directory in sorted(directories):
        try:
            info = directory.lstat()
            if not stat.S_ISDIR(info.st_mode):
                continue
            if sys.platform.startswith("linux") and (info.st_uid != os.geteuid() or info.st_mode & 0o077):
                continue
            manifest = directory / "target.json"
            info = manifest.lstat()
            if not stat.S_ISREG(info.st_mode) or info.st_size > 8192:
                continue
            details = json.loads(manifest.read_text(encoding="utf-8"))
            if details["desktop"] != desktop() or details["kind"] not in KINDS:
                continue
            # Updated Linux launchers can be in another copy of the same release
            # (e.g. VMware share vs extracted bundle). Keep legacy sessions local.
            if not compatible_launcher(details):
                continue
            candidate = RegisteredFixture(directory, details)
            if candidate.poll() is None:
                result.append(candidate)
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return result


class IndependentLab:
    """A directly launched checkout fixture. Never owns or terminates the process."""
    action_path = inspector_path = reader_socket = None
    uses_fixture_model = False
    independent = True

    def __init__(self, kind, pid):
        if kind not in DIRECT_KINDS or type(pid) is not int or pid <= 0:
            raise ValueError("Unsupported lab process.")
        self.kind, self.pid = kind, pid
        self.identity = process_identity(pid)
        self.process = self
        self.id = ("direct", kind, pid, self.identity)
        self.titles = lab_titles(kind)
        self.java = None
        self.java_bridge = False
        try:
            if sys.platform.startswith("linux"):
                proc = Path("/proc") / str(pid)
                if proc.stat().st_uid != os.geteuid():
                    raise RuntimeError("Different account. Start Inspector in the window owner's desktop session.")
                verified = self.identity and self.matches(proc)
            elif sys.platform == "win32" and self.identity:
                from .platforms.windows import process_launch
                exe, argv = process_launch(pid)
                verified = self.matches_launch(exe, argv)
            else:
                verified = False
            if not verified:
                raise RuntimeError("Unverified application. Select a supported lab window.")
        except OSError:
            raise RuntimeError("Cannot verify this process. Check that the window is still open.")
        self.check()

    def matches(self, proc):
        # No process enumeration. Only the selected lab PID and known project files.
        argv = [os.fsdecode(part) for part in (proc / "cmdline").read_bytes().rstrip(b"\0").split(b"\0")]
        return self.matches_launch((proc / "exe").resolve(), argv, proc / "cwd")

    def matches_launch(self, exe, argv, cwd=None):
        def resolve(argument):
            path = Path(argument)
            if not path.is_absolute():
                if cwd is None:
                    return None
                path = cwd / path
            return path.resolve()

        name = exe.name.lower()
        if self.kind == "qt":
            if not re.fullmatch(r"(?:platform-)?python(?:w|3(?:[.]\d+)?)?(?:[.]exe)?", name) or len(argv) != 2:
                return False
            return resolve(argv[1]) == (capture.ROOT / "playground/qt/playground.py").resolve()
        mains = {"javafx": ("AccessibleFxLab", "FxPlayground"), "swing": ("Playground",),
                 "awt": ("AwtPlayground",)}
        if name not in ("java", "java.exe", "javaw.exe") or len(argv) < 4 or argv[-1] not in mains[self.kind]:
            return False
        if argv[-3] not in ("-cp", "-classpath", "--class-path"):
            return False
        jar = resolve(argv[-2].split(os.pathsep)[0])
        known = ("playground/java/build/fx-playground.jar", ".runtime/javafx/playground.jar") if (
            self.kind == "javafx") else ("playground/java/build/playground.jar",)
        if jar not in {(capture.ROOT / path).resolve() for path in known} or not jar.is_file():
            return False
        self.java = exe
        self.java_bridge = self.kind != "javafx" or argv[-1] == "AccessibleFxLab"
        return True

    def poll(self):
        return None if valid_process(self.pid, self.identity) else 1

    def check(self):
        if self.poll() is not None:
            raise RuntimeError("The selected fixture exited. Launch a new session.")

    def close(self):
        reader = getattr(self, "uia_reader", None)
        if reader is not None:
            reader.close()
            self.uia_reader = None


def clicked_target(point, current=None):
    """Resolve a unique verified lab process, never a title or coordinates alone."""
    if sys.platform.startswith("linux"):
        from .platforms.x11_windows import window_at
        window = window_at(point)
        if window is None:
            return None
        pid, title = window.pid, window.title
    else:
        platform = capture.adapter()
        pid, handle = platform.clicked_window(point)
        title = platform.window_title(handle) if handle else ""
    candidates = [target for target in registered_targets() if target.pid == pid]
    if current is not None and current.pid == pid and current.process.poll() is None:
        if not hasattr(current, "id"):  # In-process test harness owns its fixture.
            candidates.append(current)
        elif not candidates and getattr(current, "independent", False):
            candidates.append(current)
    if not candidates:
        for kind in DIRECT_KINDS:
            if title in lab_titles(kind):
                candidates.append(IndependentLab(kind, pid))
                break
    if len(candidates) > 1:
        raise RuntimeError("Multiple sessions match. Close duplicate windows and try again.")
    if not candidates:
        return None
    session = candidates[0]
    if sys.platform.startswith("linux"):
        title = window.title
        if title not in session.titles:
            return None
    else:
        matches = [title for title, hwnd in capture.adapter().windows(session).items() if hwnd and hwnd == handle]
        if len(matches) != 1:
            return None
        title = matches[0]
    return session, title


def serve_atspi(request, session):
    """Use the fixture launcher's private accessibility bus with its own PID scope."""
    platform = capture.adapter()
    if not isinstance(request, list) or len(request) != 2 or not isinstance(request[1], list):
        raise ValueError("Unsupported fixture reader request.")
    method, arguments = request
    if method == "snapshot" and len(arguments) == 1 and arguments[0] in session.titles:
        return platform.snapshot(session, arguments[0], Event())
    if method == "windows" and not arguments:
        return platform.windows(session)
    raise ValueError("Unsupported fixture reader request.")


def reader_server(path, session):
    class Handler(socketserver.BaseRequestHandler):
        def handle(self):
            self.request.settimeout(1.0)
            try:
                credentials = self.request.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("iII"))
                _, uid, _ = struct.unpack("iII", credentials)
                if uid != os.geteuid():
                    return
                with self.request.makefile("rb") as stream:
                    request = json.loads(stream.read(4096).decode("ascii"))
                response = (True, serve_atspi(request, session))
            except (ValueError, TypeError, OSError, RuntimeError) as error:
                response = (False, str(error))
            try:
                self.request.sendall(json.dumps(response).encode("ascii"))
            except OSError:
                pass  # The Inspector may have cancelled the scan.

    server = socketserver.UnixStreamServer(str(path), Handler)
    server.timeout = 0.3
    return server


def launch(kind):
    directory_root = "/tmp" if sys.platform.startswith("linux") else None
    with tempfile.TemporaryDirectory(prefix=PREFIX, dir=directory_root) as directory_name:
        directory = Path(directory_name)
        session = capture.FixtureSession(kind, directory=directory)
        server = None
        try:
            if sys.platform.startswith("linux") and not session.uses_fixture_model:
                server = reader_server(directory / "reader.sock", session)
            manifest = dict(protocol=PROTOCOL, root=str(capture.ROOT), desktop=desktop(), kind=kind, pid=session.pid,
                            launcher_pid=os.getpid(), launcher_identity=process_identity(os.getpid()),
                            identity=process_identity(session.pid), model=session.uses_fixture_model,
                            preloader=session.preloader)
            temporary = directory / "target.tmp"
            temporary.write_text(json.dumps(manifest), encoding="utf-8")
            os.replace(str(temporary), str(directory / "target.json"))
            print(session.titles[0], flush=True)
            if server is None:
                return session.process.wait()
            while session.process.poll() is None:
                server.handle_request()
            if session.process.returncode:
                session.check()
            return 0
        finally:
            if server is not None:
                server.server_close()
            session.close()


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=KINDS)
    options = parser.parse_args(arguments)

    def stop(signum, frame):
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, stop)
    if os.name == "nt":
        signal.signal(signal.SIGBREAK, stop)
    try:
        return launch(options.kind)
    except KeyboardInterrupt:
        return 130
    except (OSError, RuntimeError) as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
