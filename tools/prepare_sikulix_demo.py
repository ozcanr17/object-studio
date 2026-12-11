"""Export live fixture components and prepare a sample for the SikuliX IDE."""

from pathlib import Path

from object_studio.export import Preview, definitions
from object_studio.fixture_client import Fixture


DEMO = Path("fixture_demo.sikuli/fixture_demo.py")


def main():
    checkout = Path(__file__).resolve().parent.parent
    destination = checkout / ".evidence" / "sikulix-demo"
    records = []
    for kind in ("qt", "swing"):
        with Fixture(str(checkout), kind) as fixture:
            steps = (
                ("General", (("Name", "textbox"), ("Enabled", "checkbox"))),
                ("Lists", (("Inventory List", "list"),)),
            )
            for tab, components in steps:
                if tab != "General":
                    fixture.open_tab(tab)
                rows = fixture.components()
                for label, role in components:
                    matches = [row for row in rows
                               if (row["tab"], row["label"], row["role"], row["availability"])
                               == (tab, label, role, "observed")]
                    if len(matches) != 1:
                        raise RuntimeError("{} / {} / {} · {} matches".format(kind, tab, label, len(matches)))
                    records.extend(matches)
    files = definitions(records, project=True)
    files[DEMO] = (checkout / "examples" / "sikulix_fixture_demo.py").read_bytes()
    Preview(destination, files).write()
    print(destination / DEMO.parent)


if __name__ == "__main__":
    main()
