# Unreleased changes

Changes merged into `development` that have not yet been released to `main`.

---

## New features

- **Page-view logging.** Set `log-url:` in `config.yml` and the renderer posts one JSON record per page view (time, site, page, folder, section, category, session) to that URL. `session` is a random id kept in memory only, so it groups one visit and nothing is stored on the reader's device. `tools/log_receiver.py` is a small self-hosted receiver that appends the records to a CSV file. See `docs/reference-config.md` → *Page-view logging*.
