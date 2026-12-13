import copy
import datetime
from hashlib import sha256
import json
import keyword
import re
import unicodedata
from collections import Counter

from .colors import color_family


SCHEMA = 1
COLORS = ("foreground", "background", "border")
FIXTURE_TABS = {
    "qt": ("General", "Appearance", "Lists", "Validation", "Advanced", "Graphics"),
    "swing": ("General", "Appearance", "Lists", "Validation", "Advanced", "Graphics"),
    "awt": (),
    "gtk": ("General", "Appearance"),
    "javafx": ("General", "Lists", "Validation", "Advanced", "Temperature"),
}
RESERVED = set(keyword.kwlist) | {
    "print", "exec", "none", "true", "false", "async", "await",
    "components", "fixture_catalog", "fixture_example", "__debug__",
}


def property_value(value=None, status="unsupported", source=None):
    data = {"status": status}
    if status == "supported":
        data["value"] = value
    if source:
        data["source"] = source
    return data


def describe_colors(properties):
    for name in COLORS:
        observed_color = properties.get(name, {})
        family = (color_family(observed_color.get("value"))
                  if isinstance(observed_color, dict) and observed_color.get("status") == "supported" else None)
        if family:
            properties[name + "_family"] = property_value(family, "supported", "Approximate sRGB color family")
        else:
            properties.pop(name + "_family", None)


def snake_case(text):
    text = unicodedata.normalize("NFKD", text.casefold().replace("ı", "i"))
    ascii_text = text.encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "_", ascii_text).strip("_")


def valid_alias(alias):
    return alias not in RESERVED and bool(re.fullmatch(r"[a-z_][a-z0-9_]*", alias))


def suggestion(window, tab, panel, role, label):
    if not label.strip():
        return ""
    token = {"radio": "radio_button", "toggle": "switch_button", "tabitem": "tab"}.get(role, role)
    type_first = ("combobox", "comboboxlist", "list", "table", "tree", "group", "label",
                  "tabitem", "slider", "date", "canvas")
    name = (token, label) if role in type_first else (label, token)
    value = snake_case(" ".join(filter(None, (window, tab, panel) + name)))
    if not valid_alias(value):
        value = "component_" + value
    return value


def generic_label(label):
    return bool(re.fullmatch(r"(field|input|edit|control|alan|girdi)\s*\d*", label.strip(), re.IGNORECASE))


def naming_label(label, properties, fixture_key=""):
    caption = properties.get("caption", {}).get("value")
    return caption or (fixture_key if not label.strip() or generic_label(label) else label) or label


def unit_target(record):
    association = record["properties"].get("unit_for")
    if isinstance(association, dict) and association.get("status") == "supported":
        value = association.get("value")
        if isinstance(value, str) and snake_case(value):
            return value
    return ""


def option_names(record):
    """Map unambiguous combo choices to Python identifiers without losing their source text."""
    observed_options = record["properties"].get("options", {})
    owner = record.get("alias", "")
    if record["role"] != "combobox" or not valid_alias(owner) or observed_options.get("status") != "supported":
        return {}
    values = observed_options["value"]
    if not isinstance(values, list) or not all(isinstance(value, str) for value in values):
        return {}
    distinct = Counter(values)
    ambiguous = record["properties"].get("ambiguous_options", {}).get("value", [])
    stems = {value: snake_case(value) for value in distinct if distinct[value] == 1 and value not in ambiguous}
    short = {value: "_".join(stem.split("_")[:5]) for value, stem in stems.items()}
    counts = Counter(short.values())
    candidates = {value: suffix if counts[suffix] == 1 else stems[value] for value, suffix in short.items()}
    counts = Counter(candidates.values())
    names = {}
    for value, suffix in candidates.items():
        if not suffix or counts[suffix] > 1:
            digest = sha256(value.encode("utf-8")).hexdigest()[:12]
            suffix = "{}_{}".format(suffix or "choice", digest)
        names[value] = owner + "_item_" + suffix
    return names


def observed(row, fixture, source):
    window, tab, panel = row["window"], row.get("tab", ""), row.get("panel", "")
    label, role = row["label"], row["role"]
    props = copy.deepcopy(row.get("properties", {}))
    for key in COLORS:
        props.setdefault(key, property_value(status="unknown", source="No accessible color value"))
    describe_colors(props)
    for key in ("enabled", "visible", "selected", "value", "read_only", "options", "class",
                "rows", "columns", "shapes"):
        props.setdefault(key, property_value())
    if label == "Geometry canvas":
        props["shapes"] = property_value(status="unsupported", source="Painted shapes have no accessible nodes")
    visible = props["visible"]
    locator = {"fixture": fixture, "window": window, "tab": tab, "panel": panel,
               "role": role, "accessible_name": label, "ancestor_names": row.get("ancestors", [])}
    if row.get("fixture_key"):
        locator["fixture_key"] = row["fixture_key"]
    record = {
        "source": source, "fixture": fixture, "window": window, "tab": tab, "panel": panel,
        "role": role, "label": label, "locator": locator, "properties": props,
        "observation": copy.deepcopy(row.get("observation", {})),
        "tab_order": row.get("tab_order", []), "layout_order": row.get("layout_order", []),
        "description": "",
        "availability": "hidden" if visible.get("value") is False else "observed",
        "observed_at": datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat(),
    }
    record["alias"] = default_alias(record)
    return record


def key(record):
    return json.dumps(record["locator"], sort_keys=True, ensure_ascii=False)


def is_qt_tab_scroll(fixture, role, label, parent_role):
    return (fixture == "qt" and role == "button" and label.casefold() in ("scroll left", "scroll right")
            and parent_role.lower() in ("tab", "page tab list"))


def display_role(record):
    role = record["role"]
    variant = record["properties"].get("control_variant", {})
    if (role == "combobox" and variant.get("status") == "supported"
            and variant.get("value") == "comboboxlist"):
        return "comboboxlist"
    return role


def scope_title(record, prefix=""):
    names = record.get("scope_names", {})
    if prefix:
        return names.get("tab:" + prefix, prefix.rsplit(" › ", 1)[-1])
    return names.get("window", record["window"])


def display_tab(record):
    parts = record["tab"].split(" › ") if record["tab"] else ()
    return " › ".join(scope_title(record, " › ".join(parts[:i])) for i in range(1, len(parts) + 1))


def default_alias(record):
    window = record["fixture"] + " " + scope_title(record)
    if record["role"] == "window":
        name = snake_case(window)
        return name if valid_alias(name) else "window_" + name
    label = record.get("display_label") if not record["label"].strip() else None
    label = label or naming_label(record["label"], record["properties"], record["locator"].get("fixture_key", ""))
    if not label.strip() or generic_label(label):
        native = record.get("observation", {}).get("provider_properties", {})
        for field in ("AutomationElementIdentifiers.AutomationIdProperty", "accessible_id"):
            identity = native.get(field, {})
            value = identity.get("value")
            if (identity.get("status") == "supported" and isinstance(value, str)
                    and re.search(r"[A-Za-z]", value) and not generic_label(value)):
                label = value
                break
    tab = display_tab(record)
    if record["role"] == "tabitem" and tab:
        tab, _, label = tab.rpartition(" › ")
    panel = "" if record["role"] == "group" and record["panel"] == record["label"] else record["panel"]
    measurement = unit_target(record)
    if measurement:
        return suggestion(window, tab, panel, "unit_button", measurement)
    return suggestion(window, tab, panel, display_role(record), label)


def generated_aliases(record):
    """Recognize the automatic names written before control type tokens were updated."""
    role = record["role"]
    label = naming_label(record["label"], record["properties"], record["locator"].get("fixture_key", ""))
    prefix = " ".join((record["fixture"], scope_title(record), display_tab(record), record["panel"]))
    result = {default_alias(record)}
    if role == "window":
        for title in (record["label"], scope_title(record) + " " + record["fixture"]):
            result.add(snake_case(title))
    if unit_target(record):
        result.add(suggestion(record["fixture"] + " " + scope_title(record), display_tab(record),
                              record["panel"], display_role(record), label))
    if label and role in ("combobox", "list", "table", "tree", "label", "radio", "toggle", "slider", "date", "canvas"):
        result.add(snake_case(" ".join((prefix, label, role))))
        if role == "combobox":
            result.add(snake_case(" ".join((prefix, role, label))))
    return result


def suggest_missing_names(record, records, role_name):
    label = record.get("display_label") or naming_label(record["label"], record["properties"]).strip()
    if not label:
        candidates = [record["properties"].get("caption", {}).get("value"), record["locator"].get("fixture_key")]
        candidates.extend(candidate.get("value") for candidate in record.get("identity_candidates", [])
                          if candidate.get("matches_in_window_snapshot") == 1
                          and candidate.get("field") in ("AutomationId", "accessible_id",
                                                         "AutomationElementIdentifiers.AutomationIdProperty"))
        candidates.extend(reversed(record["locator"].get("ancestor_names", [])))
        known = {record["window"], record["panel"]}
        known.update(record["tab"].split(" › "))
        candidates.extend(ancestor.get("label") for ancestor in reversed(record.get("observation", {}).get("ancestors", []))
                          if ancestor.get("role", "").lower() in ("group", "grouping", "panel", "pane", "section")
                          and ancestor.get("label") not in known)
        label = next((value for value in candidates if isinstance(value, str)
                      and re.search(r"[^\W\d_]", value) and not generic_label(value)), "")
        if not label:
            used_labels = {(other.get("display_label") or other["label"]).casefold() for other in records
                           if other is not record and all(other[field] == record[field]
                           for field in ("fixture", "window", "tab", "panel"))}
            label = role_name
            index = 2
            while label.casefold() in used_labels:
                label = "{} {}".format(role_name, index)
                index += 1
    alias = record["alias"]
    if not valid_alias(alias):
        if record["role"] in ("window", "tabitem") or unit_target(record):
            stem = default_alias(record)
        else:
            stem = suggestion(record["fixture"] + " " + scope_title(record), display_tab(record),
                              record["panel"], display_role(record), label)
        alias = stem
        taken = {other["alias"] for other in records}
        index = 2
        while alias in taken:
            alias = "{}_{}".format(stem, index)
            index += 1
    return label, alias


def review_records(records):
    """Return individual rows, including every member of a collision."""
    aliases = Counter(record["alias"] for record in records)
    selectors = Counter(key(record) for record in records)
    findings = []
    for record in records:
        alias = record["alias"]
        props = record["properties"]
        if not record["label"].strip() and not record.get("display_label", "").strip():
            findings.append((record, "missing_label"))
        if not alias.strip():
            findings.append((record, "missing_alias"))
        elif not valid_alias(alias):
            findings.append((record, "invalid_alias"))
        elif aliases[alias] > 1:
            findings.append((record, "duplicate_alias"))
        if record.get("ambiguous") or selectors[key(record)] > 1:
            findings.append((record, "ambiguous"))
        if record["availability"] == "unavailable":
            findings.append((record, "unavailable"))
        if props.get("options", {}).get("status") == "supported" and (
                props.get("options_coverage", {}).get("value") != "complete"):
            findings.append((record, "partial_options"))
        if props.get("ambiguous_options", {}).get("value"):
            findings.append((record, "duplicate_options"))
        if props.get("cell_access", {}).get("status") == "unavailable":
            findings.append((record, "partial_table"))
    return findings


class Catalog:
    def __init__(self, records=()):
        self.records = list(copy.deepcopy(records))

    @classmethod
    def load(cls, path):
        with path.open(encoding="utf-8") as handle:
            return cls.from_document(json.load(handle))

    @classmethod
    def from_document(cls, data):
        if (not isinstance(data, dict) or data.get("schema") != SCHEMA
                or data.get("format") != "object-studio-fixtures"):
            raise ValueError("Unsupported Object Studio catalog format.")
        records = data.get("components")
        if not isinstance(records, list):
            raise ValueError("Catalog components must be a list.")
        required = {"label", "alias", "description", "window", "tab", "panel",
                    "role", "fixture", "source", "availability", "observed_at"}
        for record in records:
            if (not isinstance(record, dict)
                    or any(not isinstance(record.get(field), str) for field in required)
                    or record["fixture"] not in FIXTURE_TABS
                    or not isinstance(record.get("locator"), dict)
                    or not isinstance(record.get("properties"), dict)):
                raise ValueError("Invalid fixture component in catalog.")
            names = record.get("scope_names", {})
            if not isinstance(names, dict) or any(not isinstance(value, str) for value in names.values()):
                raise ValueError("Invalid fixture component in catalog.")
            if not isinstance(record.get("display_label", ""), str) or not isinstance(record.get("observation", {}), dict):
                raise ValueError("Invalid fixture observation in catalog.")
            describe_colors(record["properties"])
        restored = []
        for record in records:
            ancestors = record.get("observation", {}).get("ancestors", [])
            parent = ancestors[-1] if isinstance(ancestors, list) and ancestors else {}
            parent_role = parent.get("role", "") if isinstance(parent, dict) else ""
            if isinstance(parent_role, str) and is_qt_tab_scroll(record["fixture"], record["role"],
                                                                record["label"], parent_role):
                continue
            if (record["role"] == "tree" or unit_target(record)) and record["alias"] in generated_aliases(record):
                record = dict(record, alias=default_alias(record))
            restored.append(record)
        return cls(restored)

    def rename_scope(self, fixture, window, prefix, new_name):
        new_name = new_name.strip()
        if not new_name or any(char in new_name for char in "\r\n"):
            raise ValueError("Tek satırlık bir ad girin.")
        affected = [record for record in self.records if record["fixture"] == fixture and record["window"] == window]
        if not affected:
            raise ValueError("Yeniden adlandırılacak kapsam bulunamadı.")
        parent, _, _ = prefix.rpartition(" › ")
        if prefix:
            parts = prefix.split(" › ")
            siblings = {" › ".join(record["tab"].split(" › ")[:len(parts)]) for record in affected
                        if record["tab"] and len(record["tab"].split(" › ")) >= len(parts)}
            if any(other != prefix and other.rpartition(" › ")[0] == parent
                   and scope_title(affected[0], other).casefold() == new_name.casefold() for other in siblings):
                raise ValueError("Bu ad aynı düzeydeki başka bir sekmede kullanılıyor.")
        elif any(record["fixture"] == fixture and record["window"] != window
                 and scope_title(record).casefold() == new_name.casefold() for record in self.records):
            raise ValueError("Bu ad aynı örnekteki başka bir pencerede kullanılıyor.")
        scope = "tab:" + prefix if prefix else "window"
        names = dict(affected[0].get("scope_names", {}), **{scope: new_name})
        proposed = []
        for record in affected:
            updated = dict(record, scope_names=names)
            if record["alias"] in generated_aliases(record):
                updated["alias"] = default_alias(updated)
            proposed.append((record, updated))
        previous_keys = {id(record) for record in affected}
        aliases = Counter(record["alias"] for record in self.records if id(record) not in previous_keys)
        aliases.update(updated["alias"] for _, updated in proposed)
        if any(updated["alias"] and before["alias"] != updated["alias"] and aliases[updated["alias"]] > 1
               for before, updated in proposed):
            raise ValueError("Yeni ad bir Python adı çakışmasına neden oluyor.")
        for before, updated in proposed:
            before.update(updated)

    def merge(self, incoming, fixture, window, covered_tabs=None):
        """Merge complete window/tab snapshots or a partial Pick without erasing prior observations."""
        seen = Counter(key(record) for record in incoming)
        previous = {key(record): record for record in self.records if not record.get("ambiguous")}
        names = next((record["scope_names"] for record in self.records
                      if record["fixture"] == fixture and record["window"] == window and "scope_names" in record), None)
        proposed = []
        changes = []
        for record in incoming:
            record = copy.deepcopy(record)
            identity = key(record)
            if names is not None:
                record["scope_names"] = dict(names)
                record["alias"] = default_alias(record)
            record["ambiguous"] = seen[identity] > 1
            old = previous.get(identity)
            if old and not record["ambiguous"]:
                record["description"] = old["description"]
                if old.get("display_label"):
                    record["display_label"] = old["display_label"]
                if old["alias"] and old["alias"] not in generated_aliases(old):
                    record["alias"] = old["alias"]
                else:
                    record["alias"] = default_alias(record)
                previous_options = old["properties"].get("options", {}).get("value", [])
                new_options = record["properties"].get("options", {}).get("value", [])
                exact = record["properties"].get("options_coverage", {}).get("value") == "complete"
                if previous_options and not exact:
                    options = list(dict.fromkeys(previous_options + new_options))
                    record["properties"]["options"] = property_value(options, "supported", record["source"])
                    record["properties"]["options_coverage"] = property_value(
                        status="unknown", source="Accumulated accessibility observations")
                duplicates = set() if exact else set(old["properties"].get("ambiguous_options", {}).get("value", []))
                duplicates.update(record["properties"].get("ambiguous_options", {}).get("value", []))
                if duplicates:
                    record["properties"]["ambiguous_options"] = property_value(
                        sorted(duplicates), "supported", record["source"])
                comparable = dict(record, observed_at=old["observed_at"])
                if comparable == old:
                    record = old
                else:
                    changes.append(("Updated", record["label"]))
            else:
                changes.append(("Ambiguous" if record["ambiguous"] else "Added", record["label"]))
            proposed.append(record)
        for record in self.records:
            if key(record) in seen:
                continue
            if (covered_tabs is not None and record["fixture"] == fixture and
                    record["window"] == window and record["tab"] in covered_tabs):
                if record.get("ambiguous"):
                    continue
                if record["availability"] != "unavailable":
                    record = dict(record, availability="unavailable")
                    changes.append(("Unavailable", record["label"]))
            proposed.append(record)
        return Catalog(proposed), changes

    def issues(self, records, option_aliases=()):
        aliases = Counter(record["alias"] for record in records)
        aliases.update(option_aliases)
        problems = []
        for record in records:
            alias = record["alias"]
            name = record["label"] or record["role"]
            if record.get("ambiguous"):
                problems.append("{} · locator matches multiple elements".format(name))
            if not valid_alias(alias):
                problems.append("{} · enter a valid snake_case alias".format(name))
        for alias in option_aliases:
            if not valid_alias(alias):
                problems.append("{} · invalid option alias".format(alias))
        for alias, count in sorted(aliases.items()):
            if alias and count > 1:
                problems.append("{} · {} aliases collide".format(alias, count))
        return problems
