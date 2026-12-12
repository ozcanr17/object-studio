# AGENTS.md — Object Studio

Object Studio is an offline PyQt5 Inspector for project-owned synthetic desktop fixtures. Inspect and act only on harness-launched Qt, Swing, standard AWT and Linux GTK fixtures, subject to each fixture's capabilities. Operational and private third-party systems, JVM attachment and instrumentation are outside this scope.

## Work in the repository

- Confirm the user's intended outcome and explicit acceptance criteria. Follow the relevant sections of `specs/`. Start from the state and open issues in [docs/handoff.md](docs/handoff.md).
- Locate the root cause. Prefer removal, simplification and reuse. Preserve established behavior, existing data and shared contracts. Keep UI text meaningful in Turkish and English.
- Read only the files and symbols needed for the current decision. Use scoped search and compact output. Read an on-demand skill only when its description fits. Delegate only independent work with clear value and when authorized. Match reasoning effort to the task.
- Verify through the normal entry point. Prefer focused tests, then use the real fixture or GUI for changes that cross those boundaries. Record measured outcomes and remaining gaps in `docs/handoff.md`. Stop once the acceptance criteria are met.

## Technical boundaries

- Keep one source tree, Python 3.6 syntax and the PyQt5 5.15.0 API subset. Test Python 3.11 separately. Python starts from source. Java fixtures have their own JDK 11 build. Windows and RHEL 8.10 are target platforms. Verify CentOS independently. Keep platform imports and offline dependencies separate. See [specs/PLATFORMS.md](specs/PLATFORMS.md).
- Keep labels, locators, aliases and snapshot-only addresses distinct. Surface ambiguous matches and unsupported, unknown or unavailable data. Long scans stay off the UI thread with cancellation.
- Export uses preview and approval before replacement, preserves manual code, and writes atomically with collision checks and backups. Keep the runtime offline. External installations, global configuration, pushes and data transfers require authorization.
