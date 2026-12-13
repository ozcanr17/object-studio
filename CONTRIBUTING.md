# Contributing to Object Studio

Use the bundled synthetic applications for reproducible reports. Include your OS, desktop session, Python and Java versions, fixture, provider, steps, expected result, and actual result. Share only synthetic catalogs and images. Report suspected vulnerabilities through GitHub private vulnerability reporting when enabled.

Run the unit suite from the checkout.

```bash
python -m unittest discover -s tests
```

For capture or GUI changes, exercise both the affected provider and the UI flow when available. Distinguish provider observations from data exposed by the synthetic fixture. Follow [the CentOS validation guide](docs/draft_matrix.md) for SikuliX and [the platform specification](specs/PLATFORMS.md) for supported versions. Keep Turkish and English UI text in sync.

Open a focused pull request and include the test result. Existing assets retain their third-party licenses and notices.
