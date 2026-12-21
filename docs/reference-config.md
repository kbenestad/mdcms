# config.yml reference

`config.yml` is the site configuration file. Only `sitename` and `navigation` are required — everything else is optional. `mdcms build` reads this file; so does `index.html` at runtime.

The first line must not be changed:

```yaml
# mdcms v0.4 | DO NOT REMOVE THIS COMMENT
```

---

## Required

```yaml
sitename: My Site              # Displayed in the browser tab, nav header, and meta tags.
navigation: sidebar            # Layout mode. sidebar or topbar. NOTE: topbar is currently broken — always use sidebar.
```

---

## Presentation

```yaml
theme: theme.yml               # Path to theme file (relative to site root). Controls colours, fonts, layout.
                               # Omit to use built-in defaults.

logo: logo.png                 # Filename in assets/images/. Shown in the nav header above the site name.
favicon: favicon.png           # Filename in assets/images/. Shown in the browser tab.
                               # Falls back to logo if not set. Required for PWA install icons.

sitedescription: A short description   # Shown below the site name in the sidebar.
                                       # Also used as the default meta description tag.

footer: "© 2026 Your Name"     # Shown at the bottom of the nav. Supports inline markdown (bold, links, etc.).
```

---

## Navigation

```yaml
homepage: pages/home.md        # Override the default landing page. Path relative to site root.
                               # Default: pages/home.md

nav-position: left             # Sidebar position. left or right. Default: left.
                               # Only applies when navigation: sidebar.

search: true                   # Show the search box. Set to false to hide it.
                               # Default: true (search is on unless explicitly disabled).
```

---

## Theme mode

```yaml
default-theme: system          # Starting colour mode. light, dark, or system.
                               # system follows the user's OS preference.
                               # Default: system.
```

---

## Code blocks

```yaml
code-copy: no                  # Copy button on every code fence. Default: yes.
                               # Set to no to render code blocks without it.
```

The button sits in the top-right corner of each fenced code block, appears on
hover (and is always visible on touch devices), and copies the block's plain
text — no syntax-highlighting markup. It applies to code fences anywhere a page
renders markdown, including inside callouts, tabs, and accordions.

---

## Layout overrides

These can also be set in theme.yml. Values here apply on top of theme.yml.

```yaml
main-width: 80em               # Maximum width of the content column. Any CSS length unit.
nav-width: 20em                # Width of the sidebar. Any CSS length unit.
```

---

## Typography overrides

These can also be set in theme.yml. Values here apply on top of theme.yml.

```yaml
font-body: "bunny:Noto Sans:400"      # Body font. Format: "provider:Font Name:weight"
font-title: "bunny:Noto Sans:700"     # Heading font.
font-code: "bunny:Fira Code:400"      # Code font.
```

Provider options: `bunny` (GDPR-safe) or `google`. Omitting the provider defaults to Bunny Fonts.

---

## Localisation

```yaml
language: en                   # BCP 47 language code. Used for date formatting fallback.

date: system                   # Date format for post dates. system uses the browser locale.
                               # Or provide a format string, e.g. DD.MM.YYYY

time: system                   # Time format. system uses the browser locale.

monthnames: January, February, March, April, May, June, July, August, September, October, November, December
                               # Override month names (comma-separated, 12 values).

monthnamesabbreviated: Jan, Feb, Mar, Apr, May, Jun, Jul, Aug, Sep, Oct, Nov, Dec
                               # Override abbreviated month names (comma-separated, 12 values).

pagenotfoundmessage: "Page not found."   # Message shown when a page cannot be loaded.
```

### Control labels (`ui-labels`)

Text on reader-facing controls: the search box, the table block, the recipe block, post-list pagination and section pagination. Each key takes a string or a per-category map (the same shape as `offline-message`). A key you leave out keeps its English default. `{name}` placeholders are filled in by the renderer.

```yaml
ui-labels:
  previous: "Previous"
  next: "Next"
  first: "First"                       # table only
  last: "Last"                         # table only
  page-of: "Page {page} of {pages}"
  goto: "Go to page"
  load-more: "Load more"               # post lists with paginate: no
  filter-placeholder: "Filter…"
  filter-column: "Filter by {column}"  # filter: column <name>
  filter-all-columns: "All columns"
  row-total: "{total} rows"
  row-count: "{shown} of {total} rows" # while a filter is active
  no-results: "No matching rows"
  enlarge: "Enlarge"
  shrink: "Shrink"
  maximise: "Maximise"
  close: "Close"
  download: "Download CSV"
  search: "Search..."                  # search box and category search
  search-no-results: "No results found"
  recipe-serves: "This serves {n} people"   # recipe block, {n} = serves:
  recipe-ingredients: "Ingredients"         # recipe block heading
```

Per category:

```yaml
ui-labels:
  next:
    en: "Next"
    nb: "Neste"
  page-of:
    en: "Page {page} of {pages}"
    nb: "Side {page} av {pages}"
```

The renderer picks the active category's value, then `default-category`'s, then `en`, then the first value.

---

## PWA (Progressive Web App)

`mdcms build` generates `manifest.json` and `service-worker.js` when `pwa: yes`.

```yaml
pwa: yes                       # Enable PWA. Generates manifest.json and service-worker.js on build.

pwa-name: "My Site"            # Full app name shown on the install prompt and splash screen.
                               # Required when pwa: yes.

pwa-shortname: "MySite"        # Short name for home screen icon labels (keep under ~12 chars).
                               # Falls back to pwa-name if omitted.

pwa-colour: "#2563EB"          # Browser chrome colour (address bar on Android Chrome).

offline-message: "You are offline. Connect and reload."
                               # Shown when a page cannot be fetched and no cached version exists.
                               # Supports per-language values (see below).
```

Multi-language offline message:

```yaml
offline-message:
  en: "You are offline. Connect and reload."
  nb: "Du er frakoblet. Koble til og last inn på nytt."
```

The renderer picks the entry matching the active category's language, then falls back to `en`, then the first entry.

Requires a `favicon.png` (192×192 px recommended) at `assets/images/favicon.png` for the PWA install icon.

---

## Content updates

Every build writes `site-version.json` — a content hash of the whole site plus the build time. This happens whether or not `pwa` is enabled and needs no configuration.

An open page polls that file on load, when the tab regains focus, when the browser comes back online, and every 15 minutes. When the hash changes, the page pulls the rebuilt service worker and reloads itself into the new content, so a site left open in a tab keeps up with the server on its own.

The service worker fetches pages, config, nav and the search index network-first and falls back to its cache when there is no network, so a reader is never served content the server has already replaced. Binary assets (images, fonts) stay cache-first.

```yaml
last-updated: yes              # Show a refresh button at the bottom of the nav, reading
                               # "Last updated: 10 November 2026 14:32" — the build time,
                               # in the reader's own time zone. Clicking it re-downloads
                               # every page and asset and reloads. Default: no.

last-updated-label: "Last updated"
                               # Optional. Overrides the label text. Supports per-language
                               # values, the same shape as offline-message.
```

Multi-language label:

```yaml
last-updated-label:
  en: "Last updated"
  nb: "Sist oppdatert"
```

The button works with or without `pwa: yes`. With a service worker it tells the worker to re-fetch every precached file with the HTTP cache bypassed; without one it re-fetches the site's content past the browser's own cache. Either way it reloads when the download finishes.

---

## Page-view logging

```yaml
log-url: "https://example.org/mdcms-log"
                               # Optional. On every page view the renderer POSTs one JSON
                               # record to this URL (navigator.sendBeacon, text/plain, so
                               # no CORS preflight). Not set: nothing is sent.
```

The record:

```json
{"time": "2026-12-17T09:52:50Z", "site": "My Docs", "page": "pages/guides/start.nb.md",
 "folder": "pages/guides", "section": "guides", "category": "nb",
 "session": "3f6c0a52-…"}
```

`page` is the file actually shown, so it carries the category suffix. `folder` is its directory. `section` is the page's `section-id`. `category` is the active category (empty when categories are off). `session` is a random id that groups the views of one visit. The renderer keeps it in the tab's `sessionStorage` (key `mdcms-session-id`): it survives a reload, a new tab starts a new session, and closing the tab deletes it.

**Receiver.** `tools/log_receiver.py` is a standard-library Python script that appends each record to a CSV file. Run it on your own server behind an HTTPS reverse proxy:

```bash
python3 tools/log_receiver.py --port 8090 --file pageviews.csv
```

Open the CSV in any spreadsheet and filter on `folder`, `section` or `category`. The receiver does not store IP addresses. Step-by-step setup (systemd, HTTPS proxy) and example queries: [page-view-logging.md](page-view-logging.md).

Two other receivers need no server of your own: `tools/cloudflare/functions/mdcms-log.js` (a Cloudflare Pages Function that writes to a D1 database) and `tools/google-apps-script/mdcms-log.gs` (a Google Apps Script web app that writes to a Google Sheet). Setup for both is in the same guide.

**Privacy.** The record holds no name, IP address or persistent id. The `session` id still links the pages one reader saw in one visit, so treat the log as pseudonymous personal data (GDPR, Thailand's PDPA and similar laws): say in your privacy notice that you log page views, keep the CSV only as long as you need it, and do not join it with data that identifies people. The id is stored in `sessionStorage` on the reader's device; under the EU ePrivacy rules (and laws such as Norway's ekomloven §3-15) storing analytics data on a device needs consent. Check the rule that applies to your site.

---

## Categories

Categories allow one site to serve multiple language or audience variants of the same content. Each page can have a variant per category using the filename suffix convention (`page.nb.md` for Norwegian).

```yaml
categories-use: yes            # Enable the category system. Default: no.

default-category:              # The category used when no ?cat= parameter is in the URL.
  code: en                     # Short code. Used in filenames (page.en.md) and URL params.
  name: English                # Display name shown in the category dropdown list.
  lang: en                     # BCP 47 language tag(s) for categories-autoselect: one tag, a
                               # comma-separated string, or a list ([nb, no, nn]). Also sets
                               # <html lang> while the category is active. Omit for a category
                               # that is not a language — it is then never auto-selected.
  message: English             # Label shown on the selector bar (trigger button). Falls back to name.
  name-latin: English          # Secondary label shown in the dropdown alongside name. Use when name
                               # is in a non-Latin script (e.g. Arabic, Devanagari) to aid recognition.
                               # Omit if name is already Latin or identical to name.
  direction: ltr               # Text direction. ltr or rtl. Default: ltr.
                               # rtl flips the nav position and content text direction.
  notfoundmessage: "Not available in this language"
                               # Short note shown in the dropdown when no variant exists for the
                               # current page. Also enables fallback: the renderer will fall back to
                               # the default-category content instead of hiding the page.
                               # Omit to hide the category from the dropdown when no variant exists.
  visibilityifnocontent: hidden  # hidden (default) or visible.
                               # hidden: category disappears from the selector when no variant exists
                               #   for the current page (unless notfoundmessage is also set).
                               # visible: category stays in the selector regardless. When the user
                               #   navigates to a page with no variant, pagenotfoundmessage is shown
                               #   in the content area. No fallback to default-category content.
  pagenotfoundmessage: "This page is not yet available in English."
                               # Message shown in the content area when a page cannot be fetched for
                               # this category. Overrides the top-level pagenotfoundmessage.
  font: NotoNastaliqUrdu-Regular.ttf
                               # Font filename inside assets/fonts/. Loaded on demand when this
                               # category is activated. Useful for scripts that need a specific font.
  line-height: 2.8             # Line height override for this category. Useful for scripts like
                               # Nastaliq that need extra vertical space. Restores to theme default
                               # when switching away.
  section-id: reference        # Limit this category to one or more nav sections. One code, a
                               # comma-separated string, or a list. Omit for a site-wide category.
                               # See "Scoped categories" below.

categories:                    # Additional categories. Each entry supports the same keys as
                               # default-category above.
  - code: nb
    name: Norsk
    direction: ltr
  - code: beta
    name: Beta
    section-id: [wmls, api]    # only offered on pages in the wmls and api sections
  - code: ar
    name: عربي
    name-latin: Arabic
    direction: rtl
    notfoundmessage: "غير متاح"
    font: NotoNastaliqUrdu-Regular.ttf
    line-height: 2.8

categories-sectionnames: same  # How section names are shown per category.
                               # same: all categories share one section name (defaultname in nav.yml).
                               # per-category: each section has a name per category (categorynames in nav.yml).

categories-selecticon: globe   # Icon shown in the category selector bar. SVG name from assets/icons/.
categories-selecttext: "Language"  # Label shown next to the icon in the category selector bar.

categories-dates: yes          # Auto-detect page.YYYYMMDD.md filename suffixes as categories —
                               # no need to declare each date in categories: above. Default: no.

categories-autoselect: yes     # Show each visitor the category whose lang: matches their browser
                               # language. Default: no. See "Automatic language selection" below.
```

### Automatic language selection (`categories-autoselect`)

With `categories-autoselect: yes`, a visitor with a Vietnamese phone lands on the Vietnamese pages, a visitor in Taiwan on Traditional Chinese, and so on. The renderer does this in the browser, so it works on any static host, in a `mdcms bundle` file and offline.

A category takes part only when it has a `lang:` key. The category code is **not** used as a language: codes can mean other things (`it` for an IT department, a date, a product version).

```yaml
categories-use: yes
categories-autoselect: yes
default-category:
  code: en
  name: English
  lang: en
categories:
  - code: vi
    name: Tiếng Việt
    lang: vi
  - code: zh-Hans
    name: 简体中文
    lang: zh-Hans              # zh-CN, zh-SG
  - code: zh-Hant
    name: 繁體中文
    lang: zh-Hant              # zh-TW, zh-HK
  - code: nb
    name: Norsk
    lang: [nb, no, nn]         # phones send any of the three
```

**Which category is shown** (the first rule that applies wins):

1. A `?cat=` in the URL. A shared link always shows what the sender saw.
2. The category the visitor last picked in the selector. It is kept in the browser's `localStorage` (key `mdcms-category`). A `?cat=` link does not change it.
3. The first of the browser's languages (`navigator.languages`, in the visitor's order) that a category's `lang:` answers. For each language the renderer tries the exact tag, then the same language, script and region, then the same language and script. So `zh-TW` finds `zh-Hant`, `zh-SG` finds `zh-Hans`, and `en-GB` finds `en`.
4. `default-category`.

Detection runs once, when the site is opened. In-site navigation never changes the category. When a category is picked automatically, the address bar shows its `?cat=`, so the URL can be shared as it is.

Date categories and scoped categories (`section-id:`) are never picked automatically.

If a page has no variant for the selected category, the usual rules apply: `notfoundmessage` falls back to the default text, and a category without it switches to `default-category`. Give language categories a `notfoundmessage` if visitors should stay in their language while the translation is incomplete.

**Search engines.** The renderer never redirects, and crawlers send no language preference, so they index `default-category` at `/`. Every language stays reachable at its own `?cat=` URL.

**Set it up on an existing site:** `mdcms config` → *Manage categories* → *Enable/disable automatic language selection*. It asks for the `lang:` of each category that has none, and suggests the code when the code is itself a language tag. Or: `mdcms config --set categories-autoselect=yes` and add the `lang:` keys by hand. `mdcms build` warns about a tag that is not valid, a tag on two categories, `lang:` on a scoped category, and a site where no category has `lang:`.

Write Norwegian as `lang: no` or in a list; the CLI quotes it as `"no"` when it writes the file, because some YAML readers take a bare `no` as "false".

### Date categories (`categories-dates`)

An alternative (or addition) to declared categories: suffix a page with a literal calendar date instead of a language code — `report.20260704.md` is the "4 July 2026" snapshot of `report.md`. `mdcms build` detects every such suffix on disk, validates it's a real date, and writes them into `nav.yml` as a generated `date-categories:` list (newest first) — the renderer reads this to populate the dropdown with entries labelled `d Mmmm YYYY`, no `categories:` entry needed.

Because a dated variant is a historical record of one page rather than a snapshot of the whole site, the nav (sidebar/topbar tree, TOC tags, pagination labels) always reflects `default-category` once any date category exists — even while a page's dated variant is the one actually being viewed. Only the content pane shows the dated content. This holds whether `default-category` itself is a date or a declared code, and whether the categories are all dates, all declared codes, or a mix.

Manage all of this — `categories-use`, `categories-dates`, `default-category`, and the `categories:` list — interactively via `mdcms config` → *Manage categories*, or hand-edit `config.yml` directly.

### Scoped categories (`section-id`)

By default a category applies to the whole site: switch to it and every page
without a variant for that code disappears from the nav. That is right for
languages, but wrong for a category that only means something to one part of
the site — a `beta` or `v1` edition of an API reference, say, where the rest of
the site has no such notion.

Give the category a `section-id:` and it is *scoped* to those nav sections:

```yaml
categories:
  - code: beta
    name: Beta
    section-id: wmls           # or: section-id: [wmls, api]
```

Inside the named sections the category behaves exactly as an unscoped one:
pages with a `.beta.md` variant are shown and served, pages without one follow
the usual `notfoundmessage` / `visibilityifnocontent` rules.

Everywhere else the site behaves as if `default-category` were active — the
other sections keep their full page list, their default-category titles and
section names, and default-category search results. The category is not offered
in the selector on those pages at all, and navigating to one of them (by nav
click, by a `?cat=` deep link, or by going Back) switches the selector back to
`default-category`.

The section codes are the `code:` values in `nav.yml`. `mdcms build` warns if a
`section-id` matches no section, since such a category would never be offered.

A category with no `section-id:` is unscoped and site-wide, as before.

#### Worked example

```
pages/
  wrsrcli/
    introduction.md
    overview.md
    page.md
  wmls/
    standard.md
    standard.beta.md
    standard.v1.md
    other.md
```

`introduction.md`, `overview.md` and `page.md` carry `section-id: wrsrcli` in
their frontmatter; the `wmls/` pages carry `section-id: wmls`. With `beta` and
`v1` both scoped to `wmls`:

| Where you are | Selector offers | Nav shows |
|---|---|---|
| any `wrsrcli` page | English only | all six pages, English titles |
| `wmls/standard.md`, English | English, Beta, V1 | all six pages, English titles |
| `wmls/standard.md`, Beta | English, Beta, V1 | `Standard (beta)` + all three `wrsrcli` pages |

`other.md` disappears while Beta is active because it has no `.beta.md`
variant — inside the scope, the ordinary per-category visibility rules still
apply. Give `beta` a `notfoundmessage:` if you would rather it stayed listed
and fell back to its English content.

#### What counts as leaving the scope

Anything that is not a page in one of the named sections, including:

- the home page, which belongs to no section unless you give it one;
- any post — posts live in `posts/` and are not part of a nav section;
- a page in any other section.

Opening one of these switches the selector back to `default-category`. That is
true whether you got there by clicking a nav link, following a `?cat=` link, or
pressing Back.

#### Interaction with other category features

- **Post lists** (the `posts-*` tags) filter on the category actually active,
  not on scope, because posts have no section to be scoped by. In practice a
  scoped category can only be active on one of its own pages, and posts with no
  variant of their own are listed under every category regardless.
- **Date categories** (`categories-dates: yes`) already pin the whole nav to
  `default-category` whenever at least one date category exists. On such a site
  scoping changes nothing about the nav — only which categories the selector
  offers, and the switch back when you leave the scope.
- **`categories-sectionnames: per-category`** resolves a section's
  `categorynames` entry against `default-category` for sections outside the
  active category's scope, so out-of-scope sections keep their normal names.

### Per-category keys summary

| Key | Required | Description |
|---|---|---|
| `code` | Yes | Short identifier used in filenames (`page.nb.md`) and the `?cat=` URL param. |
| `name` | Yes | Display name shown in the dropdown list. |
| `message` | No | Label shown on the selector trigger button. Falls back to `name`. |
| `name-latin` | No | Secondary label in the dropdown, shown alongside `name` when `name` uses a non-Latin script. |
| `direction` | No | `ltr` or `rtl`. Default: `ltr`. RTL flips nav and content direction. |
| `notfoundmessage` | No | Short note shown in the dropdown when no variant exists for the current page. Also enables fallback to default-category content. |
| `visibilityifnocontent` | No | `hidden` (default) or `visible`. `visible` keeps the category in the selector when no variant exists; navigating to it shows `pagenotfoundmessage` with no fallback to default content. |
| `pagenotfoundmessage` | No | Message shown in the content area when a page cannot be fetched for this category. Overrides the top-level `pagenotfoundmessage`. |
| `font` | No | Font filename from `assets/fonts/`. Loaded on demand when this category is activated. |
| `line-height` | No | Body line height override for this category. Restores to theme default when switching away. |
| `section-id` | No | Nav section code, comma-separated codes, or a list. Limits the category to those sections. Omit for a site-wide category. See [Scoped categories](#scoped-categories-section-id). |

---

## Reusable callout messages

Define named messages in config.yml and reference them in markdown with `message: <key>`. Useful for standard notices (e.g. AI translation warnings) used across many pages.

```yaml
callouts:
  aitranslation:               # Key name — used as message: aitranslation in markdown.
    type: warning              # Callout type: info, warning, success, error.
    en:
      title: "PLEASE NOTE:"
      text: This page has been translated with artificial intelligence.
    nb:
      title: "VENNLIGST MERK:"
      text: Denne siden er maskinoversatt.
```

Usage in a markdown page:

````markdown
```mdcms
callout-warning
message: aitranslation
```
````

---

## Full example

```yaml
# mdcms v0.4 | DO NOT REMOVE THIS COMMENT
# MD-CMS v0.4 — Site configuration

sitename: My Documentation
navigation: sidebar
theme: theme.yml

logo: logo.png
favicon: favicon.png
sitedescription: Reference documentation for My Project
footer: "© 2026 My Name — [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0)"

homepage: pages/home.md
nav-position: left
search: true
default-theme: system
code-copy: yes

pwa: yes
pwa-name: "My Documentation"
pwa-shortname: "MyDocs"
pwa-colour: "#2563EB"
offline-message:
  en: "You are offline. Connect to the internet and reload."
  nb: "Du er frakoblet. Koble til og last inn på nytt."

last-updated: yes
last-updated-label:
  en: "Last updated"
  nb: "Sist oppdatert"

language: en
pagenotfoundmessage: "Please select a page to continue."

categories-use: yes
default-category:
  code: en
  name: English
  direction: ltr
categories:
  - code: nb
    name: Norsk
    direction: ltr
    visibilityifnocontent: visible
    pagenotfoundmessage: "Denne siden er ikke tilgjengelig på norsk ennå."
  - code: ar
    name: عربي
    name-latin: Arabic
    direction: rtl
    notfoundmessage: "غير متاح"
    pagenotfoundmessage: "هذه الصفحة غير متاحة."
    font: NotoNastaliqUrdu-Regular.ttf
    line-height: 2.8
categories-sectionnames: same
categories-selecticon: globe
categories-selecttext: "Language"

callouts:
  aitranslation:
    type: warning
    en:
      title: "PLEASE NOTE:"
      text: This page has been translated with artificial intelligence. It has not been reviewed by staff.
    nb:
      title: "VENNLIGST MERK:"
      text: Denne siden er maskinoversatt og ikke gjennomgått av redaksjonen.
```
