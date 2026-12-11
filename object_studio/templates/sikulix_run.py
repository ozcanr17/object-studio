# Run this bundle in SikuliX. Exported operations use a local synthetic fixture session.

import os
import sys


bundle_path = globals().get("getBundlePath")
script_file = globals().get("__file__") or sys.argv[0]
bundle = bundle_path() if bundle_path else os.path.dirname(os.path.abspath(script_file))
project_root = os.path.dirname(os.path.normpath(bundle))
for library in ("_lib", "_lib_gen", "_image_lib"):
    sys.path.insert(0, os.path.join(project_root, PROJECT_NAME + library + ".sikuli"))

generated = __import__(PROJECT_NAME + "_lib_gen")
library = __import__(PROJECT_NAME + "_lib")


def exercise(session, alias):
    actions = generated.supported_actions(alias)
    if "read" not in actions:
        print("SKIP demo {} (available: {})".format(alias, ", ".join(actions) or "none"))
        return False

    library.prepare_component(session, alias)

    def action(name, value=None, **parameters):
        return generated.run_action(session, alias, name, value=value, timeout=library.DEFAULT_TIMEOUT, **parameters)

    props = action("read")["properties"]
    readable = sorted(name for name, prop in props.items() if prop.get("status") == "supported")
    print("PASS read {}".format(alias))
    print("    {}".format(", ".join(readable)))

    if "text" in actions:
        original = action("read", property_name="value")
        try:
            text = u"Object Studio \u00f6rnek"
            action("text", text)
            verify(action("read", property_name="value"), text, "text")
            if "clear" in actions:
                action("clear")
                verify(action("read", property_name="value"), u"", "clear")
        finally:
            action("text", original)
        print("PASS write and restore {}".format(alias))
    elif "check" in actions and "uncheck" in actions:
        original = action("read", property_name="selected")
        try:
            action("uncheck" if original else "check")
            verify(action("read", property_name="selected"), not original, "checked state")
        finally:
            action("check" if original else "uncheck")
        print("PASS check and restore {}".format(alias))
    elif "select" in actions:
        options = action("read", property_name="options")
        selected = action("read", property_name="selection")
        candidates = [option for option in options if option not in selected and options.count(option) == 1]
        if candidates:
            try:
                action("select", candidates[-1])
                verify(candidates[-1] in action("read", property_name="selection"), True, "selection")
            finally:
                if len(selected) == 1 and options.count(selected[0]) == 1:
                    action("select", selected[0])
            print("PASS select {} ({} options)".format(alias, len(options)))
    return True


def verify(actual, expected, field):
    if actual != expected:
        raise RuntimeError("Fixture {} did not reach the expected value.".format(field))


def main():
    components = sorted(generated.COMPONENTS.items())
    for kind in sorted({component["locator"]["fixture"] for _, component in components}):
        rows = [(alias, component) for alias, component in components if component["locator"]["fixture"] == kind]
        if not any(component["actions"] for _, component in rows):
            continue
        with library.open_fixture(kind) as session:
            library.before_demo(session)
            secondary_open = False
            exercised = 0
            for alias, component in rows:
                if ("read" in component["actions"] and component["locator"]["window"] == "Secondary Window"
                        and not secondary_open):
                    library.open_fixture_window(session, "Secondary Window")
                    secondary_open = True
                exercised += int(exercise(session, alias))
            print("{}: {} components tested".format(kind, exercised))


if __name__ == "__main__":
    main()
