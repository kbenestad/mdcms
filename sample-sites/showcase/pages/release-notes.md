---
title: Release notes
sort: 150
section-id: new
description: A page with dated versions — categories-dates in action.
keywords: release notes, dates, categories-dates, history, versions
---

# Release notes

This page has two older versions: `release-notes.20261214.md` and `release-notes.20260920.md`. With `categories-dates: yes` in `config.yml`, `mdcms build` finds the dates in the file names. The selector lists them, newest first, as "14 December 2026" and "20 September 2026". Pick one to see the page as it was on that day.

```mdcms callout-info
title: You are reading the current version
This is `release-notes.md`, the file with no date. Pick a date in the selector to see an older version.
```

## Latest releases

- **0.17.0** — Recipe box (`mdcms recipe`).
- **0.16.0** — Automatic language selection (`categories-autoselect`, `lang:`).
- **0.15.0** — CSV tables, `ui-labels`, faster first paint.
- **0.14.0** — Page-view logging receivers; logging in `mdcms config`.
- **0.13.0** — Page-view logging (`log-url`).

## How dated versions behave

- A dated version is a record of one page. It does not change the rest of the site.
- The navigation always uses the default category, even while you read a dated version.
- Pages without dated files do not offer the dates in the selector.
- A file name with an impossible date (`page.20261345.md`) is treated as an ordinary page.
