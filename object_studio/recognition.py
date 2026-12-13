"""Read-only evidence for the inspector. Never used to authorize an action."""
from collections import Counter, defaultdict, namedtuple

from .catalog import (display_role, identity_evidence, key, matched_caption, meaningful_name,
                      naming_label, object_order, technical_name, unique_candidate)


Assessment = namedtuple("Assessment", "level reason evidence")
Entry = namedtuple("Entry", "identity name role path assessment flags order")


def assess(record, collision=False):
    """Rate identification in the captured scope, independently of the Python alias."""
    if collision or record.get("ambiguous"):
        return Assessment("ambiguous", "collision", "")
    if record.get("availability") == "unavailable":
        return Assessment("unknown", "absent", "")
    candidates = identity_evidence(record)
    if not candidates:
        return Assessment("unknown", "no_snapshot", "")
    identifier = technical_name(record, candidates, require_evidence=True)
    if identifier:
        return Assessment("high", "identifier", identifier)
    props = record["properties"]
    caption = matched_caption(record, candidates)
    method = props.get("caption_method", {}).get("value")
    if caption and "scoped_caption" in candidates:
        if method == "provider_relation":
            return Assessment("high", "linked", caption)
        if method in ("same_name_and_layout", "adjacent_same_container"):
            return Assessment("medium", "layout", caption)
    name = record["label"]
    if meaningful_name(name) and unique_candidate(candidates.get("semantic", {})):
        return Assessment("medium", "context", name)
    return Assessment("low", "weak", "")


class ScanReport:
    """Keep one compact group per locator, preserving simultaneous collisions."""
    def __init__(self):
        self.passes = 0
        self.seconds = 0.0
        self.windows = set()
        self.sources = set()
        self.groups = {}
        self.interrupted = False

    def observe(self, snapshots, elapsed):
        self.passes += 1
        self.seconds += elapsed
        batch = defaultdict(list)
        for title, (rows, _, _, source) in snapshots:
            self.windows.add(title)
            self.sources.add(source)
            for record, _, _ in rows:
                batch[key(record)].append(record)
        for identity, records in batch.items():
            self.groups[identity] = [self.entry(identity, row, len(records)) for row in records]

    @staticmethod
    def entry(identity, record, count):
        props = record["properties"]
        assessment = assess(record, count > 1)
        flags = {assessment.level}
        if count == 1 and not record.get("ambiguous"):
            flags.add("unique")
        if not meaningful_name(record["label"]):
            flags.add("missing")
        if props.get("read_only", {}).get("value") is True:
            flags.add("readonly")
        if record["availability"] == "hidden":
            flags.add("hidden")
        field = {"textbox": "value", "slider": "value", "date": "value", "spinbox": "value",
                 "checkbox": "selected", "radio": "selected", "toggle": "selected",
                 "list": "options", "combobox": "options", "tree": "options", "table": "cells"}.get(record["role"])
        if field and props.get(field, {}).get("status") == "unsupported":
            flags.add("unsupported")
        if (props.get("cell_access", {}).get("status") == "unavailable"
                or (props.get("options", {}).get("status") == "supported"
                    and props.get("options_coverage", {}).get("value") != "complete")):
            flags.add("partial")
        name = naming_label(record) or record["label"] or record["alias"]
        path = " › ".join(filter(None, (record["window"], record["tab"], record["panel"])))
        return Entry(identity, name, display_role(record), path, assessment, flags, object_order(record))

    def entries(self):
        return sorted((entry for group in self.groups.values() for entry in group), key=lambda entry: entry.order)

    def counts(self):
        return Counter(flag for group in self.groups.values() for entry in group for flag in entry.flags)
