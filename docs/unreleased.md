# Unreleased changes

Changes merged into `development` that have not yet been released to `main`.

---

## Fixes

- **`mdcms upgrade` checks the `.deb` version again.** The standalone Linux binary could not run `dpkg-deb` to read the version of the download, so it printed a warning and skipped the check. It now runs system tools with the system's own libraries.
