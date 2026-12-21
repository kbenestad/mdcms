---
title: CLI reference
sort: 430
section-id: reference
description: Every mdcms command — register, build, config, update, upgrade, bundle, completion.
keywords: cli, mdcms, register, build, config, update, upgrade, bundle, completion
---

# CLI reference

`mdcms` is a command-line tool. It registers sites, builds `nav.yml` and `search.json`, edits `config.yml`, and keeps sites and itself up to date. Install it with `pipx install mdcms`, or download a binary for Linux, Windows or macOS from a GitHub release.

| Command | What it does |
|---|---|
| `mdcms register <name> [path]` | Registers a site. Downloads the starter template when the folder has no site. |
| `mdcms view [name]` | Lists all sites, or shows one site's details. |
| `mdcms build [name]` | Writes `nav.yml`, `search.json`, `site-version.json` and, with `pwa: yes`, the service worker. Keeps `assets/icons/` to the icons the site uses. `--path <folder>` builds without the registry (for CI). |
| `mdcms config [name]` | Menu to edit `config.yml`, install a theme, and manage pages, sections, categories and page-view logging. `--set KEY=VALUE` and `--theme NAME` work without the menu. |
| `mdcms update [name]` | Replaces the site's `index.html` and `404.html` with the CLI's version and adds new `config.yml` keys. Pages are not touched. |
| `mdcms upgrade` | Upgrades the CLI itself: pip, pipx, `.deb` or standalone binary. |
| `mdcms bundle [name]` | Writes one HTML file with the whole site inside. `--offline` also embeds the libraries and fonts. |
| `mdcms completion [shell]` | Tab completion for bash, zsh and fish, including site names. Set up automatically on the first run. |
| `mdcms delete <name>` | Removes a site from the registry. Files stay. |

## Build this site

```bash
mdcms build --path sample-sites/showcase
```

## One file for a USB stick

```bash
mdcms bundle --path sample-sites/showcase --offline --output showcase.html
```

The bundle opens from any folder, with no server and no network. It has no service worker: a single file has no origin for one.

```mdcms callout-warning
title: fetch-deps is broken
`mdcms fetch-deps` stops with a `NameError` in the current release. Use `mdcms bundle --offline` for a site that must work with no network. See `docs/knownbugs.md`.
```
