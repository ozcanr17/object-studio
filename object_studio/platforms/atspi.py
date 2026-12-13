"""AT-SPI queries scoped to the application PID of the Linux fixture."""
from collections import Counter
import ctypes as C
from ctypes.util import find_library
import json
import math
import os

from ..catalog import property_value


SOURCE = "real · Linux AT-SPI"
ACTIVATION = ("click", "press", "toggle", "activate")


def activation(service, role):
    names = [service.getName(index).lower() for index in range(service.nActions)]
    # Qt can publish both Toggle and Press for the same checkbox.
    if role in ("check box", "toggle button") and "toggle" in names:
        return [index for index, name in enumerate(names) if name == "toggle"]
    return [index for index, name in enumerate(names) if name in ACTIVATION]


def api():
    try:
        import pyatspi
    except ImportError:
        raise RuntimeError("BLOCKED · PyAT-SPI is unavailable for the active Python interpreter.")
    return pyatspi


def fixture_windows(session):
    session.check()
    pyatspi = api()
    desktop = pyatspi.Registry.getDesktop(0)
    if desktop is None:
        raise RuntimeError("BLOCKED · the AT-SPI desktop registry is unavailable.")
    matches = {}
    for app in desktop:
        if app is None or app.get_process_id() != session.pid:
            continue
        for window in app:
            if window is None:
                continue
            title = window.name
            if title in session.titles:
                matches[title] = None if title in matches else window
    return matches


def windows(session):
    if getattr(session, "reader_socket", None):
        return session.atspi_request("windows")
    return {title: title if window is not None else None for title, window in fixture_windows(session).items()}


def snapshot(session, title, cancelled):
    if getattr(session, "reader_socket", None):
        return session.atspi_request("snapshot", title, cancelled=cancelled)
    pyatspi = api()
    window = fixture_windows(session).get(title)
    if window is None:
        raise RuntimeError("BLOCKED · AT-SPI did not expose a unique harness fixture window.")
    rows = []

    def supported(value):
        return property_value(value, "supported", SOURCE)

    def native_properties(node, states, role):
        fields = {"description": lambda: node.description, "child_count": lambda: node.childCount,
                  "index_in_parent": lambda: node.getIndexInParent(), "role": lambda: role,
                  "localized_role": lambda: node.getLocalizedRoleName(),
                  "attributes": lambda: node.getAttributes(), "interfaces": lambda: node.get_interfaces(),
                  "accessible_id": lambda: node.get_accessible_id(),
                  "locale": lambda: node.get_object_locale(), "object_path": lambda: node.path,
                  "states": lambda: sorted(int(state) for state in states.getStates())}
        result = {}
        for name, query in fields.items():
            try:
                result[name] = supported(query())
            except (AttributeError, NotImplementedError):
                result[name] = property_value(status="unsupported", source=SOURCE)
            except Exception:
                result[name] = property_value(status="unavailable", source=SOURCE)
        return result

    def label_targets(node):
        try:
            return [(target.path,) for relation in node.getRelationSet()
                    if relation.getRelationType() == pyatspi.RELATION_LABEL_FOR
                    for target in (relation.getTarget(i) for i in range(relation.getNTargets()))
                    if target is not None and target.get_process_id() == session.pid]
        except (AttributeError, NotImplementedError, RuntimeError):
            return []

    def visit(node, parent=-1, depth=0):
        if cancelled.is_set():
            raise InterruptedError("Capture canceled.")
        if depth > 32 or len(rows) >= 6000:
            raise RuntimeError("AT-SPI tree exceeded the scan limit.")
        states = node.getState()
        if states.contains(pyatspi.STATE_DEFUNCT):
            raise RuntimeError("An AT-SPI node disappeared during scan. Scan again.")
        role = native_role = node.getRoleName()
        name = node.name or ""
        showing = states.contains(pyatspi.STATE_SHOWING) and (
            parent < 0 or rows[parent]["props"]["visible"]["value"] is True)
        props = {"visible": supported(showing), "enabled": supported(states.contains(pyatspi.STATE_ENABLED))}
        if states.contains(pyatspi.STATE_SELECTABLE) or role in ("check box", "toggle button", "radio button"):
            props["selected"] = supported(states.contains(pyatspi.STATE_SELECTED) or
                                          states.contains(pyatspi.STATE_CHECKED))
        rect = None
        try:
            extents = node.queryComponent().getExtents(pyatspi.DESKTOP_COORDS)
            if extents.width > 0 and extents.height > 0:
                rect = [extents.x, extents.y, extents.width, extents.height]
        except NotImplementedError:
            pass
        try:
            text = node.queryText()
            props["value"] = supported(text.getText(0, min(text.characterCount, 65536)))
            props["read_only"] = supported(not states.contains(pyatspi.STATE_EDITABLE))
            if role == "text":
                role = "edit"
        except NotImplementedError:
            pass
        # The synthetic date uses a nonnumeric Swing spinner model.
        swing_date = session.kind == "swing" and name == "Delivery Date"
        if role in ("slider", "spin button", "spinbutton", "spinner") and not swing_date:
            try:
                value = node.queryValue()
                for field, reading in (("value", value.currentValue), ("minimum", value.minimumValue),
                                       ("maximum", value.maximumValue)):
                    props[field] = supported(reading)
            except (AttributeError, NotImplementedError):
                pass
        try:
            table = node.queryTable()
            row_count, column_count = table.nRows, table.nColumns
            props["rows"] = supported(row_count)
            props["columns"] = supported(column_count)
            if 0 < column_count <= 500:
                headers = []
                for column in range(column_count):
                    try:
                        header = table.getColumnHeader(column)
                        header_name = header.name if header is not None and header.get_process_id() == session.pid else None
                    except (AttributeError, NotImplementedError, RuntimeError):
                        header_name = None
                    headers.append(header_name)
                if all(isinstance(name, str) and name.strip() for name in headers):
                    props["headers"] = supported(headers)
            total = row_count * column_count
            cells = []
            for offset in range(min(total, 500)):
                if cancelled.is_set():
                    raise InterruptedError("Capture canceled.")
                row, column = divmod(offset, column_count)
                cell = table.getAccessibleAt(row, column)
                if cell is not None and cell.get_process_id() == session.pid:
                    cells.append(dict(label=cell.name, row=row, column=column, role="cell"))
            if cells or total == 0:
                props["cells"] = supported(cells)
            if len(cells) != total:
                props["cell_access"] = property_value(status="unavailable", source=SOURCE)
        except NotImplementedError:
            pass
        try:
            selection = node.querySelection()
            count = selection.nSelectedChildren
            selected = []
            for offset in range(count):
                child = selection.getSelectedChild(offset)
                selected_name = child.name if child is not None and child.get_process_id() == session.pid else None
                if selected_name is None:
                    break
                selected.append(selected_name)
            props["selection"] = (supported(selected) if len(selected) == count else
                                  property_value(status="unavailable", source=SOURCE))
        except NotImplementedError:
            pass
        index = len(rows)
        native = native_properties(node, states, native_role)
        interfaces = native["interfaces"].get("value", [])
        if native_role in ("check box", "push button", "radio button", "toggle button") and "Action" in interfaces:
            native["activation"] = activation_observation(node)
        if role in ("list", "list box", "combo box") and "Selection" in interfaces:
            try:
                names = [child.name for child in node if child is not None
                         and child.get_process_id() == session.pid]
                native["direct_options"] = supported(names)
            except (AttributeError, NotImplementedError, RuntimeError):
                native["direct_options"] = property_value(status="unavailable", source=SOURCE)
        address = native["object_path"].get("value")
        rows.append(dict(parent=parent, depth=depth, role=role, label=name, rect=rect,
                         props=props, focused=states.contains(pyatspi.STATE_FOCUSED),
                         native_signature=(address,) if address else None,
                         relation_targets=label_targets(node) if role == "label" else [],
                         native_properties=native))
        count = native["child_count"].get("value")
        if role in ("list", "table") and type(count) is int and count >= 0:
            rows[index]["child_count"] = count
        # As on Windows, a complete table already contains every cell used by
        # the catalog. Keep the provider count without visiting them twice.
        if role == "table" and "cells" in props and "cell_access" not in props:
            if type(count) is int and count >= 0:
                return
        for child in node:
            if child is None:
                raise RuntimeError("An AT-SPI child became unavailable.")
            visit(child, index, depth + 1)

    visit(window)
    return rows, SOURCE


def activation_observation(node):
    try:
        choices = activation(node.queryAction(), node.getRoleName())
        return property_value(len(choices) == 1, "supported", SOURCE)
    except (AttributeError, NotImplementedError, RuntimeError):
        return property_value(status="unavailable", source=SOURCE)


def lab_actions(record, defaults):
    """Only expose actions with a measured interface on the visible lab control."""
    if record.get("ambiguous") or record["source"] != SOURCE or record["availability"] != "observed":
        return ()
    actions = ("read",) if "read" in defaults else ()
    props = record["properties"]
    if not props.get("enabled", {}).get("value") or not props.get("visible", {}).get("value"):
        return actions
    native = record.get("observation", {}).get("provider_properties", {})
    interfaces = native.get("interfaces", {}).get("value", [])
    role = record["role"]
    if role == "textbox" and "EditableText" in interfaces and props.get("read_only", {}).get("value") is False:
        actions += ("text", "clear")
    if native.get("activation", {}).get("value") is True and role in ("checkbox", "button", "radio", "toggle"):
        actions += ("click",)
        if role in ("checkbox", "toggle") and props.get("selected", {}).get("status") == "supported":
            actions += ("check", "uncheck")
    if role in ("slider", "spinbox") and "Value" in interfaces and all(
            props.get(field, {}).get("status") == "supported" for field in ("value", "minimum", "maximum")):
        actions += ("value",)
    options = props.get("options", {}).get("value", [])
    if role in ("list", "combobox") and options:
        selectable = Counter(native.get("direct_options", {}).get("value", []))
        if any(selectable[option] == 1 for option in options):
            actions += ("select",)
    return actions


def lab_action(session, title, record, action, value, cancelled):
    from ..fixture_registry import IndependentLab
    if not isinstance(session, IndependentLab) or action not in lab_actions(record, ()):
        raise RuntimeError("This action is not exposed by the application.")
    session.check()
    observation = record["observation"]
    address = observation["address"]
    node = fixture_windows(session).get(title)
    try:
        for index in address["tree_path"]:
            node = node[index]
        if (not address.get("object_path") or node.path != address["object_path"]
                or node.get_process_id() != session.pid or node.name != observation["label"]):
            raise RuntimeError("The control changed. Select it again.")
    except (IndexError, AttributeError, TypeError):
        raise RuntimeError("The control changed. Select it again.")
    states = node.getState()
    spi = api()
    if cancelled.is_set() or not states.contains(spi.STATE_SHOWING) or not states.contains(spi.STATE_ENABLED):
        raise RuntimeError("The control changed. Select it again.")
    if action in ("text", "clear"):
        if not states.contains(spi.STATE_EDITABLE):
            raise RuntimeError("This field is read-only.")
        expected = value if action == "text" else ""
        accepted = node.queryEditableText().setTextContents(expected)
        def matched():
            return node.queryText().getText(0, -1) == expected
    elif action == "value":
        try:
            expected = float(value)
        except (TypeError, ValueError):
            raise ValueError("Enter a number within the control's range.")
        numeric = node.queryValue()
        if not math.isfinite(expected) or not numeric.minimumValue <= expected <= numeric.maximumValue:
            raise ValueError("Enter a number within the control's range.")
        numeric.currentValue = expected
        accepted = True
        def matched():
            return math.isclose(numeric.currentValue, expected, rel_tol=1e-9, abs_tol=1e-9)
    elif action == "select":
        # Only select a direct child whose name and owning PID are proven.
        matches = [index for index, child in enumerate(node) if child is not None
                   and child.get_process_id() == session.pid and child.name == value]
        if not matches:
            raise RuntimeError("The provider did not expose the option as a selectable child.")
        if len(matches) != 1:
            raise RuntimeError("More than one option has this name.")
        selection = node.querySelection()
        accepted = selection.selectChild(matches[0])
        def matched():
            return selection.isChildSelected(matches[0])
    else:
        if action in ("check", "uncheck") and states.contains(spi.STATE_CHECKED) == (action == "check"):
            return
        actions = node.queryAction()
        role = node.getRoleName()
        if action in ("check", "uncheck") and role not in ("check box", "toggle button"):
            raise RuntimeError("The control changed. Select it again.")
        choices = activation(actions, role)
        if len(choices) != 1:
            raise RuntimeError("This action is not exposed by the application.")
        accepted = actions.doAction(choices[0])
        def matched():
            return node.getState().contains(spi.STATE_CHECKED) == (action == "check")
    if not accepted:
        raise RuntimeError("The application rejected the action.")
    if action != "click":
        for _ in range(20):
            if cancelled.wait(0.05):
                raise InterruptedError("Capture canceled.")
            if matched():
                return
        raise RuntimeError("The change could not be confirmed by reading it back.")


class X11:
    def __init__(self):
        library = find_library("X11")
        if not os.environ.get("DISPLAY") or not library:
            raise RuntimeError("BLOCKED · fixture picking requires an X11 display.")
        self.lib = C.CDLL(library)
        window, pointer, integer = C.c_ulong, C.c_void_p, C.c_int
        signatures = [
            ("XOpenDisplay", pointer, (C.c_char_p,)),
            ("XCloseDisplay", integer, (pointer,)),
            ("XDefaultRootWindow", window, (pointer,)),
            ("XInternAtom", window, (pointer, C.c_char_p, integer)),
            ("XGetWindowProperty", integer,
             (pointer, window, window, C.c_long, C.c_long, integer, window, C.POINTER(window),
              C.POINTER(integer), C.POINTER(window), C.POINTER(window), C.POINTER(pointer))),
            ("XQueryPointer", integer, (pointer, window, C.POINTER(window), C.POINTER(window),
              C.POINTER(integer), C.POINTER(integer), C.POINTER(integer), C.POINTER(integer), C.POINTER(C.c_uint))),
            ("XFree", integer, (pointer,)),
            ("XKeysymToKeycode", C.c_ubyte, (pointer, C.c_ulong)),
            ("XQueryKeymap", integer, (pointer, C.POINTER(C.c_ubyte))),
        ]
        for name, result, arguments in signatures:
            function = getattr(self.lib, name)
            function.restype, function.argtypes = result, arguments
        self.display = self.lib.XOpenDisplay(None)
        if not self.display:
            raise RuntimeError("BLOCKED · the X11 display could not be opened.")
        self.root = self.lib.XDefaultRootWindow(self.display)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.lib.XCloseDisplay(self.display)

    def property(self, window, name):
        if not window:
            return None
        atom = self.lib.XInternAtom(self.display, name, True)
        if not atom:
            return None
        kind, size, count, extra, data = C.c_ulong(), C.c_int(), C.c_ulong(), C.c_ulong(), C.c_void_p()
        self.lib.XGetWindowProperty(self.display, window, atom, 0, 1, False, 0, C.byref(kind),
                                    C.byref(size), C.byref(count), C.byref(extra), C.byref(data))
        try:
            if data and size.value == 32 and count.value == 1:
                return C.cast(data, C.POINTER(C.c_ulong))[0]
        finally:
            if data:
                self.lib.XFree(data)

    def point(self):
        root, child = C.c_ulong(), C.c_ulong()
        x, y, local_x, local_y = C.c_int(), C.c_int(), C.c_int(), C.c_int()
        state = C.c_uint()
        ok = self.lib.XQueryPointer(self.display, self.root, C.byref(root), C.byref(child), C.byref(x),
                                    C.byref(y), C.byref(local_x), C.byref(local_y), C.byref(state))
        if not ok:
            raise RuntimeError("X11 pointer is unavailable.")
        return (x.value, y.value), bool(state.value & (1 << 8))


def point():
    with X11() as x11:
        return x11.point()


def escape_pressed():
    with X11() as x11:
        code = x11.lib.XKeysymToKeycode(x11.display, 0xff1b)
        state = (C.c_ubyte * 32)()
        return bool(code and x11.lib.XQueryKeymap(x11.display, state)
                    and state[code // 8] & (1 << (code % 8)))


def active_window(session):
    with X11() as x11:
        active = x11.property(x11.root, b"_NET_ACTIVE_WINDOW")
        return x11.property(active, b"_NET_WM_PID") == session.pid, active


def pick_scope(session, position=None):
    owned, active = active_window(session)
    if not owned:
        return None, active
    if getattr(session, "reader_socket", None):
        session.check()
        if session.kind != "qt":
            return None, active
        try:
            ids = json.loads(session.inspector_path.read_text(encoding="utf-8")).get("window_ids", {})
            matches = [title for title in session.titles if ids.get(title) == active]
            return (matches[0] if len(matches) == 1 else None), active
        except (OSError, ValueError, AttributeError):
            return None, active
    pyatspi = api()
    for title, window in fixture_windows(session).items():
        if window is None or not window.getState().contains(pyatspi.STATE_ACTIVE):
            continue
        if position is not None:
            extents = window.queryComponent().getExtents(pyatspi.DESKTOP_COORDS)
            x, y = position
            if not (extents.x <= x < extents.x + extents.width and extents.y <= y < extents.y + extents.height):
                continue
        return title, active
    return None, active


def show_window(session, title):
    window = fixture_windows(session).get(title)
    return bool(window and window.queryComponent().grabFocus())
