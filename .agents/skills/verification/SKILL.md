---
name: verification
description: Verify a risky change or requested release with targeted regressions, real fixture flows and platform-specific evidence.
---

Start at the changed entry point and pick one positive case plus applicable boundary cases. For export, cover legacy import, duplicate names and a save/reopen round trip. For fixture access, distinguish unsupported, unknown, false and ambiguous. Run the smallest relevant unit suite first, then the actual harness path where the change crosses a UI, provider or packaging boundary.

Record the command, platform/runtime, observed result and any unverified acceptance criterion. Use `tests/windows_gui.py` for real Windows GUI evidence and `specs/ACCEPTANCE.md` for criteria. Put current outcomes in `docs/handoff.md` and keep detailed logs in `.evidence/`.
