# Object Studio

**Inspect desktop controls and turn what you find into reusable test code.**

Object Studio is a local, offline GUI inspection lab for Windows and Linux. It gives developers and QA engineers a way to learn what an accessibility provider exposes, organize desktop objects into a searchable catalog, and build Python or SikuliX test drafts around those objects.

[Quick start](#quick-start) · [Türkçe kullanım kılavuzu](docs/user_guide.md) · [Contributing](CONTRIBUTING.md) · [Roadmap](docs/roadmap.md)

![Object Studio displaying a JavaFX inventory table with its object tree and cell data](docs/screenshots/inspector.png)

## What you can do

- **Discover and inspect.** Capture objects while you navigate a supported synthetic target, or pick a single object. Browse nested tabs, groups and related windows in tree or table view.
- **Review what was observed.** Read values, selected options, visible table cells, identity candidates and provider information. Highlight supported objects in the target window.
- **Exercise supported controls.** Read or edit fields, choose list items, toggle controls or verify an expected value. Table assertions match columns on the same row. See the last observed value when a check times out.
- **Export data and editable test drafts.** Export core fields, all observed fields or individual fields into Python dictionaries. Each valid, unique Python name becomes a variable in `<project>_objects_lib.py`. Generate one draft per object or choose from 34 object-type templates.
- **Work offline in English or Turkish.** Keep source labels in their original language and use a common Python codebase on both platforms.

![Catalog-based Python and SikuliX test drafts using exported object names](docs/screenshots/test-templates.png)

Missing a label? Object Studio checks provider links and nearby captions in the same container. Conflicting candidates remain unresolved. [Offline development guide](docs/offline_ai_handoff.md) · [Provider experiments and limits](docs/third_party_audit.md)

## Quick start

Clone or unpack the project. Prepare the platform dependencies using the [setup guide](docs/offline_setup.md).

| Platform | Launch Object Studio | Open a separate lab fixture |
|---|---|---|
| Windows | Double-click `start.bat` | `open-qt.bat` or `open-javafx.bat` |
| Linux | `bash start.sh` | `bash open-qt.sh` or `bash open-javafx.sh` |

1. Start **Live Capture** and click inside the example window. Browse its tabs, then select an object in the tree.
2. Use **Export → Object catalog** to preview and save its data. Choose **Core fields** for a reusable locator or choose the fields you need for a smaller snapshot.
3. In **Export → Function Drafts**, choose a type and select **Edit Type Draft** for shared functions. Select a catalog object and use **Edit for This Object** for object-specific functions. Save the draft and export the result through **Function Catalog**. Press **F1** for in-app help.

For example, with the exported bundle on the Python or SikuliX import path, a script can access a saved dictionary by its object name.

```python
import playground_objects_lib as objects

table = objects.javafx_settings_window_lists_table_inventory_table
print(table["label"])
print(table["locator"])
```

The catalog stores a snapshot. For live reads and actions, run your test with the supported laboratory session and provider. [SikuliX examples](docs/sikulix_automation.md) · [Catalog format](docs/objects_format.md)

## Tested scope

The project uses bundled synthetic applications. For direct launch with Python or Java and provider-specific outcomes, see the [independent desktop guide](docs/direct_desktop.md). Available properties and actions vary by platform, control and accessibility provider. The CentOS test matrix covers Qt with AT-SPI or fixture data and JavaFX with model or scene-graph data. It records which checks exercised values and which measured geometry. Linux graphical validation uses X11.

```bash
python -m unittest discover -s tests
```

[CentOS validation matrix](docs/draft_matrix.md) · [Platform compatibility](specs/PLATFORMS.md) · [Architecture](docs/architecture.md)

## Project direction

Make desktop UI tests easier to reproduce across toolkits. Priorities are clearer provider diagnostics, dependable object identity, stable catalog imports and exports, and verifiable offline releases. Reports and patches based on minimal synthetic examples are welcome. [Roadmap](docs/roadmap.md) · [Contribution guide](CONTRIBUTING.md)

Object Studio is released under [GPL-3.0](LICENSE). Third-party assets retain their own license notices.
