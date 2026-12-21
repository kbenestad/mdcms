---
title: Tables
sort: 120
section-id: new
description: CSV tables with filter, sort, pages, enlarge, maximise and download.
keywords: table, csv, filter, sort, pagination, ui-labels, PapaParse
---

# Tables

The `mdcms table` block shows a CSV file, or CSV in the block body, as a table. The renderer loads the CSV parser (PapaParse) only when a page has a table.

## From a file

This table reads `assets/data/themes.csv`: one row for each of the 251 themes in the MD-CMS theme library.

````markdown
```mdcms table
source: assets/data/themes.csv
title: The theme library
rows: 15
filter: select Family; Theme; Body font
columns: Theme; Family; Primary (light); Primary (dark); Body font; Font size=Size
download: yes
```
````

```mdcms table
source: assets/data/themes.csv
title: The theme library
rows: 15
filter: select Family; Theme; Body font
columns: Theme; Family; Primary (light); Primary (dark); Body font; Font size=Size
download: yes
```

**Try it.**

- Pick *Family* in the dropdown and type `Blue`.
- Click *Size* twice to sort the largest fonts first. Number columns sort as numbers.
- Click **Maximise** to see the table over the whole window. Press `Esc` to close it.
- On a phone, tap a row to see all its fields.

## From the block body, with no header row

`header: no` treats every line as data. The columns are then named `A`, `B`, `C`, as in a spreadsheet.

````markdown
```mdcms table
title: Opening hours
header: no
sort: no
Monday,09:00–17:00
Tuesday,09:00–17:00
Saturday,10:00–14:00
Sunday,Closed
```
````

```mdcms table
title: Opening hours
header: no
sort: no
Monday,09:00–17:00
Tuesday,09:00–17:00
Saturday,10:00–14:00
Sunday,Closed
```

## Control text in other languages

Every word on the table controls comes from `ui-labels:` in `config.yml`. This site translates them to Norwegian and French. Pick *Norsk* in the selector: this page has no Norwegian version, but the [Norwegian recipe](pages/recipe.md) shows translated labels, and the search box changes too.

```yaml
ui-labels:
  row-count:
    nb: "{shown} av {total} rader"
    fr: "{shown} sur {total} lignes"
  download:
    nb: Last ned CSV
    fr: Télécharger le CSV
```

The same keys translate the search box, post-list pagination and section pagination. The full list is in `docs/reference-config.md`.
