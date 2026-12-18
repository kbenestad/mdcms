# Unreleased changes

Changes merged into `development` that have not yet been released to `main`.

---

- **Automated tests.** A pytest suite in `tests/` (70 tests, offline) covers version parsing, categories, `mdcms build` on the starter template and every sample site, the `mdcms upgrade` version check, and repository rules that broke past releases. `.github/workflows/tests.yml` runs it on every push and pull request, and `release.yml` runs it first: a failing test stops a release before any binary is built. Run it locally with `python3 -m pytest`.
- **Fix: last sidebar nav item hidden on mobile.** The sidebar was sized to `100vh`, which on phones is taller than the visible area while the browser toolbar shows, so the last nav item sat under the toolbar. It now fits the visible area.
