# Unreleased changes

Changes merged into `development` that have not yet been released to `main`.

---

## New features

- **Recipe block scales with servings.** A whole-number `serves:` is now a number field. Changing it rescales every quantity the renderer can read (`500`, `0,5`, `1/2`, `1 1/2`, `2-3`) and picks the singular or plural unit for the new amount. Text quantities and lines without a quantity stay as written. See `docs/reference-pages.md`.

## Fixes

- **Real italic and bold with Bunny Fonts.** Themes that use a Bunny font now load the font's italic and bold faces, so `*emphasis*` and `**strong**` no longer show faked, slanted or smeared letters. Text also shows at once in a fallback font while the web font loads (`font-display: swap`). Pages without italics download nothing extra. `mdcms bundle --offline` files are larger, because they now embed these faces too.
