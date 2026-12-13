"""Read a single verified fixture HWND using the JDK's 64-bit Java Access Bridge."""
import ctypes as C
from ctypes import wintypes as W
import json
from pathlib import Path
import sys
import time

from ..catalog import property_value
from .windows import owner, user32


REF = C.c_int64
PTR = C.POINTER
INT = C.c_int
VM = C.c_long
SOURCE = "Java Access Bridge"


class Context(C.Structure):
    _fields_ = [(name, C.c_wchar * size) for name, size in
                (("name", 1024), ("description", 1024), ("role", 256), ("role_en", 256),
                 ("states", 256), ("states_en", 256))] + [
        (name, INT) for name in ("index", "count", "x", "y", "width", "height",
                                 "component", "action", "selection", "text", "interfaces")
    ]


class TextInfo(C.Structure):
    _fields_ = [("count", INT), ("caret", INT), ("point", INT)]


class TableInfo(C.Structure):
    _fields_ = [("caption", REF), ("summary", REF), ("rows", INT), ("columns", INT),
                ("context", REF), ("table", REF)]


class CellInfo(C.Structure):
    _fields_ = [("context", REF), ("index", INT), ("row", INT), ("column", INT),
                ("row_extent", INT), ("column_extent", INT), ("selected", C.c_ubyte)]


class RelationInfo(C.Structure):
    _fields_ = [("key", C.c_wchar * 256), ("count", INT), ("targets", REF * 25)]


class RelationSetInfo(C.Structure):
    _fields_ = [("count", INT), ("relations", RelationInfo * 5)]


class ActionInfo(C.Structure):
    _fields_ = [("name", C.c_wchar * 256)]


class Actions(C.Structure):
    _fields_ = [("count", INT), ("items", ActionInfo * 256)]


class ActionsToDo(C.Structure):
    _fields_ = [("count", INT), ("items", ActionInfo * 32)]


def signature(info):
    return [info.role_en, info.name, info.index, info.x, info.y, info.width, info.height]


def value(item):
    return property_value(item, "supported", SOURCE)


class Bridge:
    def __init__(self, dll):
        if not Path(dll).is_file() or C.sizeof(C.c_void_p) != 8:
            raise RuntimeError("BLOCKED · the 64-bit Java Access Bridge DLL is unavailable in the fixture JDK.")
        self.dll = C.CDLL(dll)
        signatures = [
            ("Windows_run", None, ()),
            ("getAccessibleContextFromHWND", W.BOOL, (W.HWND, PTR(VM), PTR(REF))),
            ("getAccessibleContextInfo", W.BOOL, (VM, REF, PTR(Context))),
            ("getAccessibleChildFromContext", REF, (VM, REF, INT)),
            ("getAccessibleTextInfo", W.BOOL, (VM, REF, PTR(TextInfo), INT, INT)),
            ("getAccessibleTextRange", W.BOOL, (VM, REF, INT, INT, C.c_wchar_p, C.c_short)),
            ("getCurrentAccessibleValueFromContext", W.BOOL, (VM, REF, C.c_wchar_p, C.c_short)),
            ("getAccessibleSelectionFromContext", REF, (VM, REF, INT)),
            ("getAccessibleSelectionCountFromContext", INT, (VM, REF)),
            ("getAccessibleTableInfo", W.BOOL, (VM, REF, PTR(TableInfo))),
            ("getAccessibleTableCellInfo", W.BOOL, (VM, REF, INT, INT, PTR(CellInfo))),
            ("getAccessibleRelationSet", W.BOOL, (VM, REF, PTR(RelationSetInfo))),
            ("getAccessibleActions", W.BOOL, (VM, REF, PTR(Actions))),
            ("doAccessibleActions", W.BOOL, (VM, REF, PTR(ActionsToDo), PTR(INT))),
            ("setTextContents", W.BOOL, (VM, REF, C.c_wchar_p)),
            ("releaseJavaObject", None, (VM, REF)),
        ]
        for name, result, arguments in signatures:
            function = getattr(self.dll, name)
            function.restype = result
            function.argtypes = arguments
        self.vm = VM()
        self.rows = []

    def root(self, handle, pid):
        root = REF()
        user32.PeekMessageW.argtypes = (PTR(W.MSG), W.HWND, W.UINT, W.UINT, W.UINT)
        user32.DispatchMessageW.argtypes = (PTR(W.MSG),)
        self.dll.Windows_run()
        message = W.MSG()
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            while user32.PeekMessageW(C.byref(message), None, 0, 0, 1):
                user32.DispatchMessageW(C.byref(message))
            if owner(handle) != pid:
                raise RuntimeError("The fixture process no longer owns this window.")
            if self.dll.getAccessibleContextFromHWND(handle, C.byref(self.vm), C.byref(root)):
                return root.value
            time.sleep(0.025)
        raise RuntimeError("Windows Java Access Bridge did not expose this window. Check the target JVM's accessibility configuration.")

    def properties(self, context, info, states):
        props = {"visible": value("showing" in states), "enabled": value("enabled" in states)}
        role = info.role_en
        if role in ("page tab", "list item", "check box", "radio button", "toggle button"):
            props["selected"] = value("selected" in states or "checked" in states)
        if role in ("label", "static"):
            props["value"] = value(info.name)
        if info.text and role == "text":
            props["read_only"] = value("editable" not in states)
            text = TextInfo()
            if self.dll.getAccessibleTextInfo(self.vm, context, C.byref(text), info.x, info.y):
                length = min(max(0, text.count), 1023)
                buffer = C.create_unicode_buffer(length + 1)
                if length == 0 or self.dll.getAccessibleTextRange(
                        self.vm, context, 0, length - 1, buffer, len(buffer)):
                    props["value"] = value(buffer.value)
            props.setdefault("value", property_value(status="unavailable", source=SOURCE))
        if info.interfaces & 1 and "value" not in props:
            buffer = C.create_unicode_buffer(1024)
            if self.dll.getCurrentAccessibleValueFromContext(self.vm, context, buffer, len(buffer)):
                props["value"] = value(buffer.value)
        if info.selection and role in ("combo box", "list"):
            count = self.dll.getAccessibleSelectionCountFromContext(self.vm, context)
            if count >= 0:
                names = []
                incomplete = count > 256
                for index in range(min(count, 256)):
                    child = self.dll.getAccessibleSelectionFromContext(self.vm, context, index)
                    if not child:
                        incomplete = True
                        continue
                    try:
                        selected = Context()
                        if self.dll.getAccessibleContextInfo(self.vm, child, C.byref(selected)):
                            names.append(selected.name)
                        else:
                            incomplete = True
                    finally:
                        self.dll.releaseJavaObject(self.vm, child)
                props["selection"] = value(names)
                if incomplete:
                    props["selection_access"] = property_value(status="unavailable", source=SOURCE)
            else:
                props["selection"] = property_value(status="unavailable", source=SOURCE)
        if info.interfaces & 16:
            table = TableInfo()
            if self.dll.getAccessibleTableInfo(self.vm, context, C.byref(table)):
                props.update(rows=value(table.rows), columns=value(table.columns))
                try:
                    cells = self.table_cells(table)
                    props["cells"] = value(cells)
                    if len(cells) != table.rows * table.columns:
                        props["cell_access"] = property_value(status="unavailable", source=SOURCE)
                finally:
                    for ref in (table.caption, table.summary, table.context, table.table):
                        if ref:
                            self.dll.releaseJavaObject(self.vm, ref)
        return props

    def table_cells(self, table):
        cells = []
        for index in range(min(table.rows * table.columns, 500)):
            row, column = divmod(index, table.columns)
            cell = CellInfo()
            if not self.dll.getAccessibleTableCellInfo(self.vm, table.table, row, column, C.byref(cell)):
                continue
            if cell.context:
                try:
                    info = Context()
                    if self.dll.getAccessibleContextInfo(self.vm, cell.context, C.byref(info)):
                        cells.append(dict(label=info.name, row=row, column=column, role="cell",
                                          index=cell.index, row_extent=cell.row_extent, column_extent=cell.column_extent,
                                          selected=bool(cell.selected), description=info.description))
                finally:
                    self.dll.releaseJavaObject(self.vm, cell.context)
        return cells

    def relations(self, context):
        relations = RelationSetInfo()
        result = {}
        if self.dll.getAccessibleRelationSet(self.vm, context, C.byref(relations)):
            for relation in relations.relations[:relations.count]:
                for target in relation.targets[:relation.count]:
                    if not target:
                        continue
                    try:
                        info = Context()
                        if self.dll.getAccessibleContextInfo(self.vm, target, C.byref(info)):
                            result.setdefault(relation.key, []).append(signature(info))
                    finally:
                        self.dll.releaseJavaObject(self.vm, target)
        return result

    def activation(self, context):
        actions = Actions()
        if self.dll.getAccessibleActions(self.vm, context, C.byref(actions)):
            # Recognize Java's standard accessible click action only.
            matches = [row.name for row in actions.items[:max(0, actions.count)] if row.name.lower() == "click"]
            if len(matches) == 1:
                return matches[0]
        return None

    def act(self, context, request):
        try:
            address = request["address"]
            for index in address["native_path"]:
                child = self.dll.getAccessibleChildFromContext(self.vm, context, index)
                if not child:
                    raise RuntimeError("The control changed. Select it again.")
                self.dll.releaseJavaObject(self.vm, context)
                context = child

            def state():
                info = Context()
                if not self.dll.getAccessibleContextInfo(self.vm, context, C.byref(info)):
                    raise RuntimeError("The control changed. Select it again.")
                return info, {part.strip() for part in info.states_en.split(",")}

            info, states = state()
            if (signature(info) != address["native_signature"] or info.name != request["label"]
                    or info.role_en != request["role"] or "showing" not in states
                    or owner(request["hwnd"]) != request["pid"]):
                raise RuntimeError("The control changed. Select it again.")
            if "enabled" not in states:
                raise RuntimeError("The control is disabled.")
            action = request["action"]
            if action in ("text", "clear") and info.role_en == "text" and info.text:
                if "editable" not in states:
                    raise RuntimeError("This field is read-only.")
                expected = request["value"] if action == "text" else ""
                if "\x00" in expected or len(expected.encode("utf-16le")) // 2 > 1023:
                    raise ValueError("Java Access Bridge text is limited to 1023 UTF-16 units.")
                accepted = self.dll.setTextContents(self.vm, context, expected)

                def confirmed():
                    return self.properties(context, *state()).get("value", {}).get("value") == expected
            elif action == "click" or (action in ("check", "uncheck")
                                       and info.role_en in ("check box", "toggle button")):
                command = self.activation(context)
                if not command:
                    raise RuntimeError("This action is not exposed by the application.")
                expected = action == "check"
                if action != "click" and ("checked" in states or "selected" in states) == expected:
                    return
                perform = ActionsToDo(count=1)
                perform.items[0].name = command
                accepted = self.dll.doAccessibleActions(self.vm, context, C.byref(perform), C.byref(INT()))

                def confirmed():
                    _, flags = state()
                    return ("checked" in flags or "selected" in flags) == expected
            else:
                raise RuntimeError("This action is not exposed by the application.")
            if not accepted:
                raise RuntimeError("The application rejected the action.")
            if action != "click":
                for _ in range(20):
                    if confirmed():
                        return
                    time.sleep(0.05)
                raise RuntimeError("The change could not be confirmed by reading it back.")
        finally:
            self.dll.releaseJavaObject(self.vm, context)

    def walk(self, context, parent=-1, depth=0, path=()):
        try:
            if depth > 32 or len(self.rows) >= 6000:
                raise RuntimeError("Java accessibility tree exceeded the scan limit.")
            info = Context()
            if not self.dll.getAccessibleContextInfo(self.vm, context, C.byref(info)):
                raise RuntimeError("A Java accessibility node became unavailable during scan.")
            states = set(part.strip() for part in info.states_en.split(","))
            props = self.properties(context, info, states)
            rect = [info.x, info.y, info.width, info.height] if info.width > 0 and info.height > 0 else None
            index = len(self.rows)
            native = {field: value(getattr(info, field)) for field, _ in Context._fields_}
            native["states_en"] = value(sorted(states - {""}))
            if info.action and info.role_en in ("push button", "check box", "radio button", "toggle button"):
                command = self.activation(context)
                if command:
                    native["activation"] = value(command)
            relations = self.relations(context)
            if relations:
                native["relations"] = value(relations)
            self.rows.append(dict(parent=parent, depth=depth, role=info.role_en, label=info.name,
                                  rect=rect, focused="focused" in states, props=props, child_count=info.count,
                                  native_signature=signature(info), native_path=list(path),
                                  relation_targets=relations.get("labelFor", []), native_properties=native,
                                  fixture_data=info.description if info.description.startswith(
                                      ("os-headers:", "os-colors:", "os-combobox-scrollable:")) else ""))
            if props.get("cells") and "cell_access" not in props:
                return
            for i in range(info.count):
                child = self.dll.getAccessibleChildFromContext(self.vm, context, i)
                if child:
                    self.walk(child, index, depth + 1, path + (i,))
        finally:
            self.dll.releaseJavaObject(self.vm, context)


def main():
    request = json.load(sys.stdin)
    if owner(request["hwnd"]) != request["pid"]:
        raise RuntimeError("Fixture PID did not match the window.")
    bridge = Bridge(request["dll"])
    root = bridge.root(request["hwnd"], request["pid"])
    if request.get("action"):
        bridge.act(root, request)
        response = {"ok": True}
    else:
        bridge.walk(root)
        response = bridge.rows
    sys.stdout.buffer.write(json.dumps(response).encode("utf-8"))


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError, AttributeError, ValueError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
