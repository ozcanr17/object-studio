"""Compare stable catalog properties against an explicitly captured reference."""

from collections import defaultdict
from copy import deepcopy
import json

from .catalog import key


def indexed(records):
    result = defaultdict(list)
    for record in records:
        result[key(record)].append(record)
    return result


def compare(reference, current):
    before, after = indexed(reference), indexed(current)
    changes = []
    for identity in sorted(before.keys() | after.keys()):
        left, right = before.get(identity, []), after.get(identity, [])
        record = (right or left)[0]
        locator = record["locator"]
        if any(len(side) > 1 or any(row.get("ambiguous") for row in side) for side in (left, right)):
            changes.append(dict(kind="ambiguous", locator=locator, before=len(left), after=len(right)))
            continue
        if not left or not right:
            changes.append(dict(kind="added" if right else "missing", locator=locator,
                                before=left[0]["availability"] if left else None,
                                after=right[0]["availability"] if right else None))
            continue
        left, right = left[0], right[0]
        if left["availability"] != right["availability"]:
            changes.append(dict(kind="property", locator=locator, field="availability",
                                before=left["availability"], after=right["availability"]))
        # The capture engine can retain last-known values for hidden objects.
        # Compare values only while both observations describe present components.
        if left["availability"] != "observed" or right["availability"] != "observed":
            continue
        old, new = left["properties"], right["properties"]
        for field in sorted(old.keys() | new.keys()):
            previous, actual = old.get(field), new.get(field)
            if json.dumps(previous, sort_keys=True) != json.dumps(actual, sort_keys=True):
                changes.append(dict(kind="property", locator=locator, field=field, before=previous, after=actual))
    return deepcopy(changes)
