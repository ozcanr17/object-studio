"""Field inventory and projection for selective data exports."""

from collections import Counter

from .catalog import COLORS, option_names, property_value


CORE_RECORD_FIELDS = ("alias", "label", "display_label", "fixture", "window", "tab", "panel", "role", "source",
                      "availability", "observed_at", "description", "ambiguous", "scope_names",
                      "tab_order", "locator", "identity_candidates")
CORE_PROPERTIES = ("value", "selected", "selection", "enabled", "visible", "read_only", "caption",
                   "control_variant", "rendered_colors", "display_text", "validation_state", "apply_confirmation",
                   "applied_value", "window_title", "window_x", "window_y", "window_width", "window_height",
                   "application_id", "app_version", "region", "measurement_unit", "unit_selector", "unit_for") + tuple(
                       field for color in COLORS for field in (color, color + "_family"))
CORE_FIELDS = (tuple((name,) for name in CORE_RECORD_FIELDS)
               + (("observation", "address"),)
               + tuple(("properties", name) for name in CORE_PROPERTIES))


def core_record(record):
    result = {field: record[field] for field in CORE_RECORD_FIELDS if field in record}
    address = record.get("observation", {}).get("address")
    if isinstance(address, dict):
        result["observation"] = {"address": address}
    properties = record["properties"]
    result["properties"] = {field: properties[field] for field in CORE_PROPERTIES if field in properties}
    return result


def field_paths(node, prefix=()):
    measured_property = ((len(prefix) == 2 and prefix[0] == "properties")
                         or (len(prefix) > 2 and prefix[-2] == "provider_properties"))
    if isinstance(node, dict) and not measured_property:
        for key, value in node.items():
            yield from field_paths(value, prefix + (key,))
    else:
        yield prefix


def field_inventory(records):
    return Counter(path for record in records for path in field_paths(with_option_names(record)))


def with_option_names(record):
    names = option_names(record)
    if not names and "option_aliases" not in record["properties"]:
        return record
    props = dict(record["properties"])
    if names:
        props["option_aliases"] = property_value(names, "supported", "Object Studio")
    elif "options" in props:
        props.pop("option_aliases", None)
    return dict(record, properties=props)


def project_record(record, fields):
    projected = {}
    for path in set(fields).intersection(field_paths(record)):
        value = record
        for part in path:
            value = value[part]
        branch = projected
        for part in path[:-1]:
            branch = branch.setdefault(part, {})
        branch[path[-1]] = value
    return projected
