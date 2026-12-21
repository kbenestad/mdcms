# Unreleased changes

Changes merged into `development` that have not yet been released to `main`.

---

## New features

- **Recipe block** (`mdcms recipe`): a box with "This serves {n} people", an "Ingredients" heading and one line per ingredient (`name;quantity;unit;unit plural`). The unit is singular for a quantity of 1 and plural otherwise. Translate it in a page variant file. Labels come from `ui-labels:` (`recipe-serves`, `recipe-ingredients`). See `docs/reference-pages.md`.
