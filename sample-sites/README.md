# MD-CMS sample sites

Reference sites built with MD-CMS, plus a picker to browse them under any theme.

Open **`index.html`** (served over HTTP — see below) for a gallery that lists
every site and lets you preview it with any theme from the [`../themes/`](../themes)
library before opening it.

## Sites

| Folder | Navigation | Fonts (body / headings) | What it shows |
|---|---|---|---|
| `showcase/` | topbar | Noto Sans | Feature tour — every renderer feature, including all features since v0.6 (CSV tables, recipe box, language auto-select, scoped and dated categories, PWA) |
| `showcase-sidebar/` | sidebar | Noto Sans | The same tour with `navigation: sidebar` (a copy of `showcase/` with the nav-specific text changed) |
| `techpulse/` | topbar | Inter | News site with a large paginated post archive |
| `kitchen-table/` | topbar | Merriweather / Playfair Display | Recipe/blog site with posts; recipe pages in English, Norwegian and Italian (`mdcms recipe`, scoped categories) |
| `hearth-and-bean/` | topbar | Nunito Sans / Fraunces | Coffee shop site — menu, brewing science, and a running journal |
| `neuraldb-docs/` | topbar | Noto Sans | Product documentation |
| `modern-philosophy/` | sidebar | Source Serif 4 | Long-form textbook with nested sidebar sections |
| `velox-docs/` | sidebar | Noto Sans | Developer documentation; a 5,376-row benchmark CSV in a `mdcms table` |
| `wandering-algorithm/` | sidebar | Lora / Playfair Display | A novel, chapter by chapter |

Fonts are set in each site's `theme.yml` and load from [Bunny Fonts](https://fonts.bunny.net)
(run by bunny.net, an EU company). Every font listed is under the SIL Open Font
License. One name
means the same family for body and headings.

Each folder is a complete, self-contained MD-CMS site (`index.html`, `config.yml`,
`theme.yml`, generated `nav.yml`/`search.json`, and `pages/`, `posts/`, `assets/`).

## How the theme picker works

`index.html` reads `themes.json` (a generated manifest of every file under
`../themes/`) and, when you pick a theme, appends `?theme=<relative-path>` to the
site's launch link. The renderer honours that override in place of the theme named
in the site's `config.yml`, so the same markdown is shown in a different palette.

## Previewing the `development` branch

The picker (`index.html`) is only deployed to GitHub Pages from `main` (see
`.github/workflows/pages.yml`), so it has no built-in way to show what's on
`development`. The **Branch** selector works around that: choosing
"development (preview)" rewrites every site's launch link to jsDelivr's GitHub
CDN (`cdn.jsdelivr.net/gh/kbenestad/mdcms@development/...`), which serves that
branch's files directly — including the relative fetches the renderer makes for
`config.yml`, `nav.yml`, `pages/*.md` and theme files — so the site opens exactly
as it looks on `development`, no deploy required.

## Running locally

These are static sites but must be served over HTTP (browsers block `file://`
fetches). From the repository root:

```bash
python3 -m http.server 8800
# then open http://localhost:8800/sample-sites/
```

## Regenerating

- Rebuild a site after editing its content: `mdcms build --path sample-sites/<name>`
- Regenerate the theme manifest after adding/removing themes: re-run the small
  generator that writes `themes.json` (walks `../themes/` for `*.yml`/`*.yaml`).

Content and themes here are in the public domain via
[CC0](https://creativecommons.org/publicdomain/zero/1.0/) — use and remix freely.
