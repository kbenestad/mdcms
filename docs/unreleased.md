# Unreleased changes

Changes merged into `development` that have not yet been released to `main`.

---

## New

- **Automatic language selection.** With `categories-autoselect: yes`, a visitor sees the category whose new `lang:` key matches their browser language (`lang: vi`, `lang: zh-Hant`, `lang: [nb, no, nn]`). A `?cat=` link wins, then the visitor's last pick in the selector (remembered in the browser), then the browser languages, then `default-category`. No redirects. Set it up with `mdcms config` → *Manage categories* → *Enable/disable automatic language selection*, or `mdcms config --set categories-autoselect=yes`. `mdcms update` adds the commented-out key to `config.yml`. `mdcms build` warns about bad or duplicate tags.
- `<html lang>` now follows the active category's `lang:` (a page's `language:` frontmatter still wins), so screen readers and browser translation see the right language.

## Fixes

- `mdcms config` no longer corrupts a list value in a category (for example `section-id: [a, b]`) when it rewrites the categories block.
- `<html lang>` no longer keeps the language of the last page that set `language:` in its frontmatter.
