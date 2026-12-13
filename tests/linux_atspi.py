"""Measure the native Linux accessibility of the registered laboratory fixtures."""
import argparse
import json
import os
from pathlib import Path
import sys
from threading import Event
from time import monotonic, sleep
from unittest.mock import patch

from object_studio import capture
from object_studio.platforms import atspi


def wait_for_window(session, title):
    until = monotonic() + 10
    while monotonic() < until:
        if atspi.windows(session).get(title):
            return
        sleep(0.1)
    raise RuntimeError("AT-SPI did not publish the registered fixture window.")


def read_scope(session, scope, cancelled):
    title = session.titles[0]
    if scope:
        capture.open_fixture_tab(session, "Settings Window", scope, cancelled)
    rows, _, _, source = capture.scan(session, title, cancelled)
    if source != atspi.SOURCE:
        raise RuntimeError("The snapshot was not sourced from AT-SPI.")
    return [record for record, _, _ in rows]


def native_summary(records):
    """Require native evidence for the two known controls on the initial lab tab."""
    controls = [record for record in records if record["role"] != "window"]
    checks = {}
    probes = (("textbox", "Name", "value", "Sample"), ("checkbox", "Enabled", "selected", True))
    for role, label, field, expected in probes:
        matches = [row for row in controls if row["role"] == role and row["label"] == label]
        prop = matches[0]["properties"].get(field, {}) if len(matches) == 1 else {}
        checks[label] = (prop.get("source") == atspi.SOURCE and prop.get("status") == "supported"
                         and type(prop.get("value")) is type(expected) and prop["value"] == expected)
    status = "observed" if all(checks.values()) else "partial"
    if not controls:
        status = "window_only" if any(row["role"] == "window" for row in records) else "empty"
    return dict(status=status, controls=len(controls), checks=checks,
                roles=sorted({row["role"] for row in controls}), source=atspi.SOURCE)


def native_audit(kind):
    session = capture.FixtureSession(kind, quiet=True, native_only=True)
    try:
        if session.action_path or session.inspector_path or session.uses_fixture_model:
            raise RuntimeError("Unexpected private fixture channel in the native audit.")
        wait_for_window(session, session.titles[0])
        # Some providers announce the window before its initial controls.
        deadline = monotonic() + 3
        while True:
            summary = native_summary(read_scope(session, "", Event()))
            if summary["status"] == "observed" or monotonic() >= deadline:
                return summary
            sleep(0.3)
    finally:
        session.close()


def audit(kind):
    cancelled = Event()
    with patch.dict(os.environ, {"OBJECT_STUDIO_JAVAFX_NATIVE": "1"}):
        session = capture.FixtureSession(kind, quiet=True)
    try:
        wait_for_window(session, session.titles[0])
        scopes = ("", "Appearance", "Lists", "Advanced › Defaults") if kind in ("qt", "swing") else ("",)
        observations = {scope or "Initial": read_scope(session, scope, cancelled) for scope in scopes}
        initial = observations["Initial"]
        if kind != "javafx":
            name, = [record for record in initial if record["role"] == "textbox" and record["label"] == "Name"]
            assert name["properties"]["value"] == {"status": "supported", "source": atspi.SOURCE, "value": "Sample"}
            enabled, = [record for record in initial if record["role"] == "checkbox" and record["label"] == "Enabled"]
            assert enabled["properties"]["selected"]["value"] is True
        if kind in ("qt", "swing"):
            table, = [record["properties"] for record in observations["Lists"] if record["role"] == "table"]
            assert table["rows"]["value"] == 40 and table["columns"]["value"] == 4
            assert table["headers"]["value"] == ["ID", "Name", "Category", "Value"]
            assert any(cell["label"] == "Inventory Item 1" for cell in table["cells"]["value"])
            inventory, = [record["properties"] for record in observations["Lists"] if record["role"] == "list"]
            assert len(inventory["options"]["value"]) == 64
            modes = {record["tab"] for record in observations["Advanced › Defaults"]
                     if record["label"] == "Mode" and record["role"] == "textbox"}
            assert modes == {"Advanced › Profiles", "Advanced › Defaults"}, modes
        native_table = {}
        if kind in ("qt", "swing"):
            capture.open_fixture_tab(session, "Settings Window", "Lists", cancelled)
            native_rows, _ = atspi.snapshot(session, session.titles[0], cancelled)
            native_table, = [row["props"] for row in native_rows if row["role"] == "table"]
            assert len(native_table["cells"]["value"]) == 160
        if kind == "swing":
            original, = [record for record in observations["Lists"]
                         if record["role"] == "combobox" and record["tab"] == "Lists"]
            assert original["label"] == "Inventory Option"
            last = original["properties"]["options"]["value"][-1]
            capture.send_fixture_action(session, session.titles[0], "", original["label"], "combobox",
                                        "select", last, cancelled, tab="Lists")
            updated, = [row for row in read_scope(session, "", cancelled) if row["locator"] == original["locator"]]
            assert updated["properties"]["selection"]["value"] == [last]
            observations["Lists · changed option"] = [updated]
        seen_roles = sorted({record["role"] for rows in observations.values() for record in rows})
        return {
            "status": "window_only" if seen_roles == ["window"] else "observed",
            "java": str(session.java) if session.java else None,
            "roles": seen_roles,
            "observations": observations,
            "native_table": native_table,
        }
    finally:
        session.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    kinds = ("qt", "javafx", "awt", "swing")
    parser.add_argument("--fixture", action="append", choices=kinds)
    parser.add_argument("--json", type=Path)
    parser.add_argument("--native-only", action="store_true",
                        help="Check the Qt and JavaFX lab windows without private data or action channels.")
    args = parser.parse_args()
    if not sys.platform.startswith("linux"):
        parser.error("This probe requires a Linux AT-SPI desktop session.")
    results = {}
    if args.native_only:
        kinds = ("qt", "javafx")
        if any(kind not in kinds for kind in args.fixture or ()):
            parser.error("--native-only supports only the Qt and JavaFX samples.")
    for kind in args.fixture or kinds:
        try:
            results[kind] = native_audit(kind) if args.native_only else audit(kind)
        except (OSError, RuntimeError) as error:
            results[kind] = {"status": "blocked", "reason": str(error)}
        except (AssertionError, KeyError, ValueError) as error:
            results[kind] = {"status": "failed", "reason": repr(error)}
        result = results[kind]
        detail = result["reason"] if "reason" in result else ", ".join(result["roles"])
        if args.native_only and "checks" in result:
            detail = "{} nesne · {} · {}".format(result["controls"], ", ".join(
                "{} {}".format(name, "okundu" if ok else "doğrulanamadı")
                for name, ok in sorted(result["checks"].items())), detail or "alt nesne yok")
        print("{} · {} · {}".format(kind, result["status"], detail))
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.native_only:
        return int(any(result["status"] != "observed" for result in results.values()))
    return int(any(result["status"] in ("failed", "blocked") for result in results.values()))


if __name__ == "__main__":
    sys.exit(main())
