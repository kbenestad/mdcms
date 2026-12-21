# Unreleased changes

Changes merged into `development` that have not yet been released to `main`.

---

## New features

- **Recipe block scales with servings.** A whole-number `serves:` is now a number field. Changing it rescales every quantity the renderer can read (`500`, `0,5`, `1/2`, `1 1/2`, `2-3`) and picks the singular or plural unit for the new amount. Text quantities and lines without a quantity stay as written. See `docs/reference-pages.md`.
