# -*- coding: utf-8 -*-
"""Generated dispatch for the bundled Qt and Swing fixtures."""

from fixture_client import string_types

try:
    integer_types = (int, long)
except NameError:
    integer_types = (int,)

WINDOWS = ("Settings Window", "Secondary Window")
WINDOW_SUFFIX = {"qt": u"Qt", "swing": u"Swing"}


def resolve_window(session, window, exact=True):
    """Resolve a unique title inside the started fixture session."""
    suffix = WINDOW_SUFFIX[session.kind]
    if not isinstance(window, string_types) or not window.strip():
        raise ValueError("Provide a fixture window title.")
    if type(exact) is not bool:
        raise ValueError("exact must be True or False.")
    title = window.strip()
    matches = []
    for known in WINDOWS:
        caption = u"{} · {}".format(known, suffix)
        if exact:
            match = title in (known, caption)
        else:
            match = title.lower() in caption.lower()
        if match:
            matches.append(known)
    if len(matches) != 1:
        raise ValueError("Fixture window title is unknown or ambiguous.")
    return matches[0]


def selector(alias):
    try:
        return COMPONENTS[alias]
    except KeyError:
        raise ValueError("Unknown exported component: {}".format(alias))


def supported_actions(alias):
    return tuple(selector(alias)["actions"])


def target_component(session, alias, window, exact):
    component = selector(alias)
    locator = component["locator"]
    if session.kind != locator["fixture"]:
        raise ValueError("The component belongs to a different fixture.")
    expected = locator["window"]
    if resolve_window(session, expected if window is None else window, exact) != expected:
        raise ValueError("The window does not contain this exported component.")
    return component


def component_region(session, alias, window=None, exact=True, timeout=None):
    component = target_component(session, alias, window, exact)
    return session.component_region(component, timeout=timeout)


def region_coordinates(region):
    if region is None or isinstance(region, (list, tuple)):
        return region
    try:
        return region.getX(), region.getY(), region.getW(), region.getH()
    except AttributeError:
        raise ValueError("Provide a SikuliX Region or a tuple of x, y, width and height.")


def property_value(record, field):
    prop = record["properties"].get(field, {})
    if prop.get("status") != "supported":
        raise ValueError("Fixture property unavailable: " + field)
    return prop["value"]


def table_cell(record, row, column):
    if isinstance(column, string_types):
        headers = property_value(record, "headers")
        if headers.count(column) != 1:
            raise ValueError("Table column does not match a single header.")
        column = headers.index(column)
    if any(type(index) not in integer_types or index < 0 for index in (row, column)):
        raise ValueError("Provide zero-based row and column indices or a column header.")
    for cell in property_value(record, "cells"):
        if (cell["row"], cell["column"]) == (row, column):
            return cell["label"]
    raise ValueError("Fixture cell unavailable.")


def run_action(session, alias, action, value=None, window=None, exact=True,
               region=None, timeout=None, property_name=None, row=None, column=None):
    """Run a supported operation through the fixture. Writes are sent once."""
    component = target_component(session, alias, window, exact)
    if action not in component["actions"]:
        raise ValueError("Operation is unavailable for this exported component: " + action)
    region = region_coordinates(region)
    if action in ("read", "cell"):
        current = session.operate(component, "read", region=region, timeout=timeout)
        if action == "cell":
            return table_cell(current, row, column)
        return current if property_name is None else property_value(current, property_name)
    if action in ("text", "select", "value"):
        if action == "value" and type(value) in integer_types:
            value = str(value)
        if not isinstance(value, string_types):
            raise ValueError("Provide the text, option or new value.")
    else:
        value = ""
    return session.operate(component, action, value=value, region=region, timeout=timeout)
