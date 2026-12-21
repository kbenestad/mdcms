---
title: Languages
sort: 110
section-id: new
description: Automatic language selection, scoped categories and dated page versions.
keywords: categories, language, autoselect, lang, scoped, section-id, dates
---

# Languages

This site has three language categories. Each one shows a different feature.

| Category | Code | Where it applies | Feature |
|---|---|---|---|
| English | `en` | Whole site | The `default-category`. |
| Norsk | `nb` | Whole site | Picked for a browser set to Norwegian. |
| Français | `fr` | Only the **New** section | A *scoped* category. |

## Automatic language selection

`categories-autoselect: yes` shows each visitor the category whose `lang:` matches their browser language. The category code is never used as a language.

```yaml
categories-use: yes
categories-autoselect: yes
default-category:
  code: en
  name: English
  lang: en
categories:
  - code: nb
    name: Norsk
    lang: [nb, "no", nn]      # phones send any of the three
```

The first rule that applies wins:

1. A `?cat=` in the URL.
2. The category the visitor last picked in the selector (saved in the browser).
3. The first browser language that a category's `lang:` matches.
4. `default-category`.

**Try it.** Open this site in a private window with the browser language set to Norwegian. The home page opens in Norwegian, and the address bar shows `?cat=nb`.

Quote `"no"` in a list: some YAML readers take a bare `no` as "false".

## Scoped categories

`fr` has `section-id: new`. It is offered only on pages in this section. On every other page the site behaves as if `en` were active, and the selector does not offer French.

```yaml
  - code: fr
    name: Français
    section-id: new
    notfoundmessage: "Pas encore traduit"
```

**Try it.** Pick *Français* in the selector on the [Recipe](pages/recipe.md) page. Then open *Home*: the selector goes back to English.

Scoped categories are never picked automatically, so `fr` has no `lang:`.

## Dated page versions

`categories-dates: yes` turns a file such as `release-notes.20261214.md` into the "14 December 2026" version of `release-notes.md`. The dates appear in the selector, newest first. See [Release notes](pages/release-notes.md).

```mdcms callout-warning
title: The nav ignores dated versions
When a site has any dated page, the navigation always uses the default category. Nav titles do not change when you pick *Norsk* on this site. Only the page content changes.
```
