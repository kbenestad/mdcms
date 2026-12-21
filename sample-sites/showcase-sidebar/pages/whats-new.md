---
title: What's new since v0.6
sort: 100
section-id: new
description: Every feature added to MD-CMS since v0.6, with a link to the page that shows it.
keywords: changelog, new features, release, version
---

# What's new since v0.6

This section shows the features added to MD-CMS after v0.6. Each row in the table below names the release, the feature and the page where you can try it.

The table is itself a feature: a `mdcms table` block with the CSV in the block body. Filter it, sort a column, or tap a row on a phone.

```mdcms table
title: Features by release
filter: select Area; Release
rows: 12
Release,Area,Feature,Try it
0.6.7,Markdown,Inline footnotes,[Markdown extras](pages/markdown.md)
0.6.8,CLI,`mdcms update` and `mdcms upgrade`,[CLI reference](pages/ref-cli.md)
0.6.9,Tags,`toc-section` and `toc-page`,[Contents](pages/contents.md)
0.6.9,Navigation,Previous / Next through a section (`pagination: on`),The arrows on every page in this section
0.6.9,Categories,Dated page versions (`categories-dates`),[Release notes](pages/release-notes.md)
0.6.9,CLI,Pages / sections / categories in `mdcms config`,[CLI reference](pages/ref-cli.md)
0.6.9,Navigation,Browser Back and Forward work,Any page
0.6.11,Navigation,Sidebar panel toggle beside the dark-mode button,The button next to the dark-mode button
0.6.11,Markdown,Task lists without bullets,[Markdown extras](pages/markdown.md)
0.6.13,Posts,Post lists stack on phones,[Blog](pages/blog.md)
0.6.13,CLI,`mdcms bundle`: one self-contained HTML file,[CLI reference](pages/ref-cli.md)
0.8.0,CLI,`assets/icons/` trimmed to the icons in use,[CLI reference](pages/ref-cli.md)
0.9.0,Markdown,Copy button on code blocks,[Code and images](pages/code-and-images.md)
0.9.1,Markdown,Standalone images are centred,[Code and images](pages/code-and-images.md)
0.10.0,Categories,Scoped categories (`section-id:` on a category),[Languages](pages/languages.md)
0.11.0,CLI,Tab completion for bash / zsh / fish,[CLI reference](pages/ref-cli.md)
0.11.0,Markdown,Tables written with no header row,[Markdown extras](pages/markdown.md)
0.12.0,Offline,PWA sites update when the content changes,[Offline and updates](pages/offline-and-updates.md)
0.12.0,Offline,`last-updated` refresh button,Foot of the sidebar
0.12.0,Hosting,GitHub Pages: `.nojekyll` and `404.html`,[Offline and updates](pages/offline-and-updates.md)
0.12.0,Layout,`nav-width` and `main-width` in `config.yml`,[Offline and updates](pages/offline-and-updates.md)
0.13.0,Analytics,Page-view logging (`log-url`),[Offline and updates](pages/offline-and-updates.md)
0.14.0,Analytics,Log receivers for Cloudflare D1 and Google Sheets,[Offline and updates](pages/offline-and-updates.md)
0.15.0,Tags,CSV tables (`mdcms table`),[Tables](pages/tables.md)
0.15.0,Languages,Translatable control text (`ui-labels`),[Tables](pages/tables.md)
0.15.0,Speed,Faster first paint; libraries load on demand,[Code and images](pages/code-and-images.md)
0.15.0,Layout,Sidebar fits the visible screen on phones,Open this site on a phone
0.16.0,Languages,Automatic language selection (`categories-autoselect`),[Languages](pages/languages.md)
0.17.0,Tags,Recipe box (`mdcms recipe`),[Recipe](pages/recipe.md)
```

## Moving through this section

The **New** section has `pagination: on` in `nav.yml`. Each page in it gets Previous and Next links at the bottom, and again at the top right under the language selector. The order follows the nav: page `sort`, then file name.

```yaml
# nav.yml
sections:
  - code: new
    defaultname: New
    sort: 105
    pagination: on
```

## A topbar version

This site is the sidebar copy of the **MD-CMS Showcase** sample site, which has the same content with `navigation: topbar`. Here you can try the sidebar panel toggle (the button next to the dark-mode button) and the phone layout of the sidebar.
