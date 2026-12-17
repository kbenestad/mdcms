# Unreleased changes

Changes merged into `development` that have not yet been released to `main`.

---

## Fixes

- **Release builds work again.** The Apple Silicon build moved from the retired `macos-14` runner to `macos-15`. Since v0.12.0 that retired runner had stopped every release from publishing binaries, so `mdcms upgrade` kept installing v0.11.0.
