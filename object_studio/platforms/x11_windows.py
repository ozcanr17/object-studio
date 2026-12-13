"""Resolve one native click through X11 window-manager frames, without AT-SPI."""
from collections import namedtuple
import ctypes as C
from ctypes.util import find_library
from functools import lru_cache


Window = namedtuple("Window", "id pid title")


class Translation(C.Structure):
    _fields_ = [("response", C.c_uint8), ("same_screen", C.c_uint8), ("sequence", C.c_uint16),
                ("length", C.c_uint32), ("child", C.c_uint32)]


class Reply(C.Structure):
    _fields_ = [("response", C.c_uint8), ("format", C.c_uint8), ("sequence", C.c_uint16),
                ("length", C.c_uint32), ("type", C.c_uint32),
                ("remaining", C.c_uint32), ("count", C.c_uint32)]


class Iterator(C.Structure):
    _fields_ = [("data", C.POINTER(C.c_uint32)), ("remaining", C.c_int), ("index", C.c_int)]


@lru_cache(maxsize=1)
def libraries():
    xcb = C.CDLL(find_library("xcb") or "libxcb.so.1")
    libc = C.CDLL(None)
    ptr, uint = C.c_void_p, C.c_uint32
    signatures = (
        (xcb, "xcb_connect", ptr, (C.c_char_p, C.POINTER(C.c_int))),
        (xcb, "xcb_connection_has_error", C.c_int, (ptr,)),
        (xcb, "xcb_disconnect", None, (ptr,)),
        (xcb, "xcb_get_setup", ptr, (ptr,)),
        (xcb, "xcb_setup_roots_iterator", Iterator, (ptr,)),
        (xcb, "xcb_screen_next", None, (C.POINTER(Iterator),)),
        (xcb, "xcb_intern_atom", uint, (ptr, C.c_uint8, C.c_uint16, C.c_char_p)),
        (xcb, "xcb_intern_atom_reply", C.POINTER(C.c_uint32), (ptr, uint, ptr)),
        (xcb, "xcb_translate_coordinates", uint, (ptr, uint, uint, C.c_int16, C.c_int16)),
        (xcb, "xcb_translate_coordinates_reply", C.POINTER(Translation), (ptr, uint, ptr)),
        (xcb, "xcb_get_property", uint, (ptr, C.c_uint8, uint, uint, uint, uint, uint)),
        (xcb, "xcb_get_property_reply", C.POINTER(Reply), (ptr, uint, ptr)),
        (xcb, "xcb_get_property_value", ptr, (C.POINTER(Reply),)),
        (libc, "free", None, (ptr,)),
    )
    for library, name, result, arguments in signatures:
        function = getattr(library, name)
        function.restype, function.argtypes = result, arguments
    return xcb, libc


def window_at(point):
    try:
        xcb, libc = libraries()
    except OSError:
        return None
    screen = C.c_int()
    connection = xcb.xcb_connect(None, C.byref(screen))
    try:
        if xcb.xcb_connection_has_error(connection):
            return None
        root = xcb.xcb_setup_roots_iterator(xcb.xcb_get_setup(connection))
        for _ in range(screen.value):
            xcb.xcb_screen_next(C.byref(root))
        if not root.remaining:
            return None
        names = (b"_NET_WM_PID", b"_NET_WM_NAME", b"WM_NAME")
        cookies = {name: xcb.xcb_intern_atom(connection, True, len(name), name) for name in names}
        atoms = {}
        for name, cookie in cookies.items():
            reply = xcb.xcb_intern_atom_reply(connection, cookie, None)
            if reply:
                atoms[name] = reply[2]
                libc.free(reply)

        def request(window, name):
            atom = atoms.get(name)
            return xcb.xcb_get_property(connection, False, window, atom, 0, 0, 256) if atom else None

        def value(cookie):
            reply = xcb.xcb_get_property_reply(connection, cookie, None) if cookie is not None else None
            if not reply:
                return None
            try:
                contents = reply.contents
                raw = xcb.xcb_get_property_value(reply)
                if contents.format == 32:
                    return C.cast(raw, C.POINTER(C.c_uint32))[:contents.count]
                if contents.format == 8:
                    return C.string_at(raw, contents.count).decode("utf-8", "replace")
            finally:
                libc.free(reply)

        # Starting at the root prevents selecting an obscured fixture by bounds alone.
        window = root.data[0]
        for _ in range(16):
            cookie = xcb.xcb_translate_coordinates(connection, root.data[0], window, *point)
            reply = xcb.xcb_translate_coordinates_reply(connection, cookie, None)
            if not reply:
                return None
            window = reply.contents.child if reply.contents.same_screen else 0
            libc.free(reply)
            if not window:
                return None
            pids = value(request(window, b"_NET_WM_PID"))
            if isinstance(pids, list) and len(pids) == 1:
                title = value(request(window, b"_NET_WM_NAME")) or value(request(window, b"WM_NAME"))
                return Window(window, pids[0], title if isinstance(title, str) else "")
        return None
    finally:
        xcb.xcb_disconnect(connection)
