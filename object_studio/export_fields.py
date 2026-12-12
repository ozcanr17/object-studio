"""Field inventory and projection for selective data exports."""

from collections import Counter


def field_paths(node, prefix=()):
    measured_property = ((len(prefix) == 2 and prefix[0] == "properties")
                         or (len(prefix) > 2 and prefix[-2] == "provider_properties"))
    if isinstance(node, dict) and not measured_property:
        for key, value in node.items():
            yield from field_paths(value, prefix + (key,))
    else:
        yield prefix


def field_inventory(records):
    return Counter(path for record in records for path in field_paths(record))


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
