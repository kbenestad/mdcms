# Unreleased changes

Changes merged into `development` that have not yet been released to `main`.

---

- **Automated tests.** A pytest suite in `tests/` (70 tests, offline) covers version parsing, categories, `mdcms build` on the starter template and every sample site, the `mdcms upgrade` version check, and repository rules that broke past releases. `.github/workflows/tests.yml` runs it on every push and pull request, and `release.yml` runs it first: a failing test stops a release before any binary is built. Run it locally with `python3 -m pytest`.
- **Fix: last sidebar nav item hidden on mobile.** The sidebar was sized to `100vh`, which on phones is taller than the visible area while the browser toolbar shows, so the last nav item sat under the toolbar. It now fits the visible area.
- **New: CSV tables (`mdcms table` block).** Show a CSV file, or CSV in the block body, as a table with filter (all columns, one column, or a column dropdown), click-to-sort columns, pages (First/Previous/Next/Last/Go to), an Enlarge button (fills the main area), a Maximise overlay, sticky headers, right-aligned number columns, inline Markdown in cells, an optional download button, and a tap-a-row detail view on phones. CSV without a header row gets spreadsheet column names (A, B, C …). Parsed with PapaParse, a new CDN library (`mdcms bundle --offline` embeds it). See `docs/reference-pages.md`.
- **New: `ui-labels:` in `config.yml`.** Translate the text on reader controls: the search box, the table block, post-list pagination and section pagination. Each label takes a string or a per-category map. Post-list pagination now reads "Page 1 of 2" and "Go to page" (was "Page 1/2" and "Jump to page").
- **Faster page load.** The renderer now fetches `config.yml`, `nav.yml` and the icons at the same time, and no longer waits for `search.json` before it shows the page (search data loads after the page shows). highlight.js, fuse.js and PapaParse load only when a page has code, a search starts, or a page has a table. Measured on a throttled mobile connection (slow 4G, 4× CPU) on the velox-docs sample: first visit 2.67 s → 1.44 s, repeat visit 1.10 s → 0.61 s until the page text shows. `mdcms bundle --offline` still embeds all libraries.
- **Fix: callout icons requested twice.** A theme that names a stock callout icon made each of the four callout icons download twice on every page load.
