# Page reference — frontmatter and mdcms tags

All keys you can use inside a markdown page in `pages/` or `posts/`.

A page has two parts:

````markdown
---
# Frontmatter (YAML, optional except for title)
title: My Page
---

Markdown body goes here.

```mdcms
toc
```

Regular markdown, plus mdcms code blocks for callouts, table of contents, post lists.

````

---

## Frontmatter

The YAML block delimited by `---` at the top of the file. Read by `mdcms build` to populate `nav.yml` and `search.json`, and by `index.html` at runtime to set the page title, dates, and meta tags.

```yaml
---
title: Page Title              # REQUIRED. Browser tab title, nav label, h1 fallback.
                               # Without this, the page is skipped from nav.yml.

sort: 100                      # Position in the nav within its section. Lower = higher.
                               # Default: 100. Tiebreaker is filename.

section-id: guides             # Assigns this page to a section. Must match (or auto-create)
                               # a code: in nav.yml. Omit to leave unsectioned.

draft: true                    # Excludes the page from nav.yml AND search.json.
                               # Default: false.

author: Jane Doe               # Shown in the meta line under the page title (pages with author or created).

created: 2026-05-18 14:30      # Publish date. Format: YYYY-MM-DD or YYYY-MM-DD HH:MM.
                               # Required for posts to appear in posts-* tag listings.
                               # Used as the sort key in chronological/reverse-chronological lists.

modified: 2026-05-19 09:15     # Last-modified date. Shown next to created date if set.

description: Short summary     # Used for the <meta name="description"> tag.
                               # Falls back to config.yml sitedescription if omitted.

keywords: foo, bar, baz        # Comma-separated. Indexed in search.json.

language: en                   # BCP 47 code. Sets the <html lang=""> attribute when this page is loaded.
                               # Doesn't filter pages — that's what categories are for.
---
```

**Category variants** are not a frontmatter field — they are encoded in the filename. `about.nb.md` is the Norwegian variant of `about.md`, provided `nb` is declared in `config.yml` under `categories:`. Alternatively, `about.20260704.md` is a *date* category — no declaration needed, just `categories-dates: yes`; see `reference-config.md`'s Categories section.

A category can also be limited to part of the site: give it a `section-id:` in `config.yml` and it only applies to pages in those nav sections, leaving the rest of the site on `default-category`. See *Scoped categories* in `reference-config.md`.

Pages and posts can also be created, edited, and deleted interactively via `mdcms config` → *Manage pages*, instead of hand-writing files.

---

## mdcms code blocks

Fenced blocks with the `mdcms` language tag are intercepted by the renderer and replaced with dynamic HTML. The tag name goes either on the fence line or on the first line of the block:

````markdown
```mdcms callout-info
title: Heads up
This is the body.
```
````

…is equivalent to:

````markdown
```mdcms
callout-info
title: Heads up
This is the body.
```
````

Inside the block, lines matching `key: value` are parsed as options. The first non-matching line begins the body.

---

### Callout tags — `callout-info`, `callout-warning`, `callout-success`, `callout-error`

A bordered, tinted box for notes, warnings, success messages, errors. Colour and icon come from `theme.yml` (`callouts:` block); fall back to built-in defaults.

````markdown
```mdcms callout-info
title: Note                    # Optional. Bold title row with icon. Omit for a body-only callout.
icon: lightbulb                # Optional. Override the default icon. Use an SVG name from assets/icons/.
message: aitranslation         # Optional. Resolves title + body from config.yml callouts: block.
                               # Takes precedence over inline title/body.

Body text supports **full markdown** — bold, *italics*, `code`,
[links](https://example.com), lists, etc.

- item one
- item two
```
````

**Behaviour:**
- Type comes from the tag name suffix (`info`/`warning`/`success`/`error`).
- `message: <key>` looks up the named block in `config.yml`. When matched, the message's title and body override any inline values. The message's `type:` also overrides the tag type.
- For multi-language messages, the renderer picks the entry for the active category, then the default category, then the first key.

---

### Table of contents — `toc`, `toc-section`, `toc-page`

Three related tags render a table of contents. All exclude the page containing the tag from any page list and only list visible, non-draft pages in the active category — or, for sections outside a scoped category's reach (and on any site with date categories), in `default-category`, matching what the nav shows.

**`toc`** — every section, grouped and sorted.

````markdown
```mdcms
toc
```
````

Output is grouped by nav section in section sort order; pages within each section follow their own `sort:`.

**`toc-section`** — a single section only.

````markdown
```mdcms
toc-section
```
````

With no argument, it lists the pages of the section the current page belongs to (or the unsectioned pages, if the current page has no `section-id`). Pass a section id to list a specific section regardless of the current page — all three spellings are equivalent:

````markdown
```mdcms
toc-section reference
```
````

````markdown
```mdcms
toc-section: reference
```
````

````markdown
```mdcms
toc-section
section: reference
```
````

**`toc-page`** — an in-page table of contents: a linked, indented list of the current page's own headings (`h2`–`h6`). Each entry is an anchor that jumps to that heading; deeper headings are indented under their parents.

````markdown
```mdcms
toc-page
```
````

Apart from `toc-section`'s section id (in any of the three spellings above), none of these take options.

---

### Post listings — `posts-created-*`

Generate a chronologically sorted list of posts (files in `posts/`). Requires each post to have a `created:` value in frontmatter.

The grammar:

```
posts-created-<order>[-<modifier>]
  order:    chronological | reversechronological
  modifier: byyear | byyearmonth | lastyear | lastmonth   (optional)
```

- `byyear` / `byyearmonth` — group output by year, or by year-and-month. A year
  dropdown is shown when more than one year has posts (`selectyear: no` hides
  it; `defaultyear: 2025` picks the initially shown year — default is the
  current year, falling back to the newest year with posts).
- `lastyear` / `lastmonth` — filter to posts from the last 365/30 days.
- No modifier — flat list of all posts.

All variants work (verified in-browser, July 2026).

````markdown
```mdcms
posts-created-reversechronological
limit: 10                      # Batch/page size. Default: all (batches of 20).

paginate: yes                  # Pagination mode:
                               # yes   — full pagination bar: "Page x/y",
                               #         Previous/Next buttons, jump-to-page.
                               # no    — show <limit> posts with a "Load more"
                               #         button (default).
                               # none  — show only the first <limit> posts,
                               #         no controls.
```
````

On narrow viewports (≤ 600px) each list item stacks into two lines — date and
time on top, the title link underneath — with extra space below the link to
separate it from the next item.

**Category filtering:** When `categories-use: yes`, the listing automatically filters to the active category. Posts with no variant of their own are listed under every category. Scoping a category with `section-id:` does not change this — posts are not part of a nav section, so there is nothing to scope them by.

---

### Tabs — `tab-underline`, `tab-filled`, `tab`

A horizontal tab strip with a single visible content panel. The active tab is set with `default: selected`; if no item carries that value the first item is selected automatically.

| Tag name | Appearance |
|---|---|
| `tab-underline` | Labels in a row; active tab marked with a 2 px underline in the accent colour. |
| `tab` | Alias for `tab-underline`. |
| `tab-filled` | Each label is a chip with a filled background; active chip inverts to the page background with an accent border. |

The body of the block is YAML. It must start with `items:` followed by a list of item objects.

````markdown
```mdcms tab-underline
items:
  - title: npm
    default: selected
    content: |
      ```bash
      npm install mdcms
      ```
  - title: pnpm
    content: |
      ```bash
      pnpm add mdcms
      ```
  - title: yarn
    content: |
      ```bash
      yarn add mdcms
      ```
```
````

**Per-item keys:**

| Key | Required | Notes |
|---|---|---|
| `title` | yes | Label on the tab button. Plain text only. |
| `content` | yes | Tab panel body. Full Markdown, use `\|` for multi-line. |
| `default` | no | `selected` — open on load. If no item is `selected`, the first item is used. |
| `title-style` | no | Heading level for screen readers. One of `"#"` … `"######"` or `""` (default). Does not affect visual size. |

---

### Accordions — `accordion-underline`, `accordion-filled`, `accordion`

Stacked collapsible items. Each item has a clickable header and a body that expands below it. Any number of items can be open simultaneously.

| Tag name | Appearance |
|---|---|
| `accordion-underline` | Header separated from the content by a 2 px bar in the accent or nav colour; open content has a matching 1 px border on three sides. |
| `accordion` | Alias for `accordion-underline`. |
| `accordion-filled` | Closed header is a filled chip; when open the item becomes a single bordered card with the header fill at the top and the page background below. |

````markdown
```mdcms accordion
items:
  - title: What is MD-CMS?
    default: open
    content: |
      A single-file browser renderer. No build pipeline, no compilation,
      no server required.
  - title: How do I install it?
    content: |
      Run `pip install mdcms` or download a binary from the GitHub releases page.
  - title: Does it work offline?
    content: |
      Yes — run `mdcms fetch-deps` to bundle vendor assets locally, then enable
      `pwa: yes` in `config.yml` for full offline support.
```
````

**Per-item keys:**

| Key | Required | Notes |
|---|---|---|
| `title` | yes | Header label. Plain text only. |
| `content` | yes | Body shown when expanded. Full Markdown, use `\|` for multi-line. |
| `default` | no | `open` — expanded on load. `closed` or omitted — collapsed. Multiple items may be `open`. |
| `title-style` | no | Heading level for screen readers. One of `"#"` … `"######"` or `""` (default). Does not affect visual size. |

**How the colour adapts to themes:** The bar/border colour and the chip fill are derived automatically from the active theme. On themes where the sidebar background is visually distinct from the page (dark nav on a light page, or a coloured nav), the components use the nav colour as their fill. On subtle themes where sidebar and page backgrounds are near-identical, the accent colour is used instead. No per-theme config is needed.

---

### Tables from CSV — `table`

Shows CSV data as a table. The reader can filter, sort and page through the rows. The CSV comes from a file (`source:`) or from the block body. The renderer parses it with [PapaParse](https://www.papaparse.com/). It loads PapaParse from jsDelivr the first time a page has a table, so pages without tables do not download it.

````markdown
```mdcms table
source: assets/data/members.csv
title: Members
title-level: ###
rows: 25
filter: select Name; Town
columns: Name=Full name; Town; Born=Year of birth
download: yes
```
````

With the CSV in the block body (the first line that is not `key: value` starts the CSV):

````markdown
```mdcms table
title: Opening hours
header: no
Monday,09-17
Tuesday,09-17
```
````

**Keys** (all optional):

| Key | Values | Default | What it does |
|---|---|---|---|
| `source` | site-relative path | — | CSV file to load, e.g. `assets/data/members.csv`. Without it, the block body is the CSV. |
| `title` | text | — | Heading above the table. No title, no heading. The heading gets an anchor id. |
| `title-level` | `#` … `######` | `###` | Heading level of `title`, as in the accordion `title-style`. |
| `header` | `yes` \| `no` | `yes` | `yes`: the first row holds the column names. `no`: every row is data, and the columns are named `A`, `B`, `C` … as in a spreadsheet. Use those names in `columns:` and `filter:`. |
| `delimiter` | `auto` \| `,` \| `;` \| `tab` \| any character | `auto` | Field separator. `auto` detects `,`, `;` and tab. Excel in Norwegian (and other comma-decimal locales) saves "CSV" with `;`. |
| `columns` | `name=Label; name; …` | all columns | Selects, orders and renames the columns. A name without `=Label` keeps its own name. Columns not in the list are hidden. Names match the CSV header, not case-sensitive. |
| `rows` | number | all rows | Rows per page. Adds First, Previous, Page x of y, Next, Last and Go to page controls when there is more than one page. |
| `filter` | `all` \| `column <name>` \| `select` \| `select <name>; <name>` | no filter | `all`: one text box, searches every visible column. `column Town`: one text box that searches only that column; its placeholder says so. `select`: a text box plus a dropdown to pick the column to search ("All columns" or one column). `select Name; Town` limits the dropdown to those columns. Matching is case-insensitive and finds the text anywhere in the cell. |
| `sort` | `yes` \| `no` | `yes` | Click a column header to sort: ascending, descending, then back to file order. Number columns sort as numbers, other columns as text (natural order, so `item 2` comes before `item 10`). Empty cells go last. |
| `view` | `content` \| `full-width` | `content` | `content`: the table stays in the text column. `full-width`: the table fills the main area (the window minus the sidebar, or the whole window width under a top bar). |
| `download` | `yes` \| `no` | `no` | Adds a button that downloads the CSV. |
| `row-detail` | `list` \| `table` | `list` | On phones, tapping a row opens it in a full-screen view. `list`: each column as a bold label with the value below it. `table`: a two-column label/value table. |

**Controls**

- **Enlarge / Shrink** switches between `content` and `full-width`.
- **Maximise** opens the table in a full-window overlay that also covers the navigation. Filter, sort and page are kept. Close it with its button or `Esc`.
- On screens 600 px wide or less, Enlarge and Maximise are hidden, the table scrolls sideways, and tapping a row opens the row detail (see `row-detail`).
- The header row stays visible when the table scrolls.

**Cells.** A column where every non-empty cell is a number (`1234`, `-3.5`, `1 234,5`, `1,234.5`) is right-aligned and sorts as numbers. Cells may hold inline Markdown (links, `**bold**`, `` `code` ``). HTML in the CSV is shown as text, never as markup.

**Encoding.** Save the CSV as UTF-8. A UTF-8 byte-order mark is removed.

**Errors.** A missing file, an empty CSV, or an unknown column name in `columns:` or `filter:` shows a red error callout in the page. It names the problem.

**Categories.** The block has no per-category keys. Give a page variant (`members.nb.md`) its own `title:`, `columns:` labels and, if needed, its own `source:` file.

**Labels.** All control text (Previous, Next, Filter…, "12 of 312 rows" …) comes from `ui-labels:` in `config.yml`. See the config reference.

**Bundles and PWAs.** `mdcms bundle` embeds a CSV that a page names under `assets/`. `--offline` also embeds PapaParse. A PWA precaches every file under `assets/`.

---

### Recipe ingredients — `recipe`

Shows a recipe box: how many people the recipe serves, an "Ingredients" heading, and one line per ingredient (quantity, unit, name).

````markdown
```mdcms recipe
serves: 4
Wheat flour;500;gram;grams
nb: Hvetemel;gram
Egg;1;egg;eggs
nb: Egg;egg;egg
Milk;0.5;litre;litres
nb: Melk;liter
Butter for frying
nb: Smør til steking
```
````

**Keys**

| Key | Values | Default | What it does |
|---|---|---|---|
| `serves` | number or text | — | Fills `{n}` in the `recipe-serves` label ("This serves {n} people"). No `serves`, no line. Text such as `4-6` is shown as written. |

**Ingredient lines.** One ingredient per line, fields separated by `;`:

```
name;quantity;unit singular;unit plural
```

- `name` is required. It may hold inline Markdown (links, `**bold**`). HTML is shown as text.
- `quantity` is optional. It is shown exactly as written: `0.5`, `0,5`, `1/2` and `2-3` all work.
- Units are optional. Give none (`Eggs;2`), one (`Flour;500;g`, used for every quantity), or two (`Egg;1;egg;eggs`).
- With two units, the singular is used only when the quantity is exactly 1 (`1`, `1.0`, `1,0`). Every other quantity, including `0.5` and `1/2`, takes the plural.

**Translations (categories).** A line that starts with a category code and a colon translates the ingredient line above it:

```
<category code>: name;unit singular;unit plural
```

- There is no quantity field: the quantity comes from the ingredient line.
- An empty unit field keeps the unit of the ingredient line. With one unit given, that unit is used for every quantity.
- The ingredient line itself is the text for `default-category` and for every category that has no translation line.
- The code must be declared in `config.yml`. Otherwise the line is read as a new ingredient.

**When translation lines are used.** A reader in category `nb` sees the `nb:` lines whenever they exist. Other categories see the ingredient line. `mdcms build` lists the codes a page translates under `translations:` in `nav.yml`. On such a page, a reader in `nb` stays in `nb`: the page shows in the `nb` nav and the base file is loaded, without `notfoundmessage` and without a `.nb.md` file. Only the recipe block is translated; the rest of the page stays in the base language. If the page has a variant file (`soup.nb.md`), the variant is shown and its own block is used. Run `mdcms build` after you add a translation line.

**Labels.** "This serves {n} people" and "Ingredients" come from the `recipe-serves` and `recipe-ingredients` keys of `ui-labels:` in `config.yml`. Give per-category text there. The `{n}` placeholder lets each language put the number where its grammar wants it.

**Limits.** Quantities do not scale (no servings control). Two unit forms only: languages with more plural forms (Polish, Russian, Arabic) get the plural form for every quantity except 1.

---

## Markdown features

Standard CommonMark plus GFM (GitHub-flavoured) extensions:

- Tables
- Strikethrough (`~~text~~`)
- Task lists (`- [ ]` / `- [x]`)
- Fenced code blocks with syntax language hints (`` ```python ``) — each one gets a
  copy button in its top-right corner (turn it off with `code-copy: no` in `config.yml`)
- Autolinks

**Images are centred by default.** An image that is the whole of its paragraph — on its
own line, with or without a link wrapped around it — is centred on the page:

```markdown
![A cup of coffee](assets/images/hero.jpg)

[![A cup of coffee](assets/images/hero.jpg)](https://example.com)
```

An image sitting inline with text (a badge, a small icon mid-sentence) is left where it
falls in the text flow. Images never grow past the width of the content column.

**Raw HTML** passes through to the DOM. You can embed HTML directly:

```markdown
<meta http-equiv="refresh" content="0; url=docs/">
```

**Scripts injected via `<script>` tags in markdown do not execute** — the renderer uses `innerHTML`, which browsers block from running script tags. Use `<meta http-equiv="refresh">` for redirects.

**Links to other pages** can use either:

```markdown
[Docs](pages/docs.md)          # Internal link — rewritten to a client-side route.
[External](https://example.com)  # External — opens in new tab automatically.
```

---

## Full example

````markdown
---
title: Quick Start
sort: 100
section-id: getting-started
author: Jane Doe
created: 2026-05-18 14:30
description: How to install and run MD-CMS in five minutes.
keywords: install, setup, quickstart
---

# Quick start

Welcome. This page walks you through installing MD-CMS.

```mdcms callout-info
title: Before you begin
Make sure you have Python 3.9 or newer.
```

## Table of contents

```mdcms
toc
```

## Recent posts

```mdcms
posts-created-reversechronological
limit: 5
paginate: yes
```

## Translation notice

```mdcms callout-warning
message: aitranslation
```
````
