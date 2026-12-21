---
title: Offline and updates
sort: 160
section-id: new
description: Installable app (PWA), automatic content updates, the Last updated button, hosting and page-view logging.
keywords: pwa, offline, service worker, site-version.json, last-updated, log-url, github pages
---

# Offline and updates

## Install this site as an app

This site has `pwa: yes`. `mdcms build` writes a `manifest.json` and a service worker, so a browser can install the site and read pages offline. An offline page that was never opened shows the `offline-message` text, in the active language.

```yaml
pwa: yes
pwa-name: "MD-CMS Showcase"
pwa-shortname: "Showcase"
pwa-colour: "#2563EB"
offline-message:
  en: "You are offline. Pages you have not opened before are unavailable."
  nb: "Du er frakoblet. Sider du ikke har åpnet før, er utilgjengelige."
```

## A site left open updates itself

Every build writes `site-version.json` with a hash of every file. The renderer checks it when the page loads, when the tab gets focus, when the browser comes back online, and every 15 minutes. When the hash changes, the page reloads once with the new content. This works with and without a service worker.

## The Last updated button

`last-updated: yes` adds a button with the build time, in the reader's time zone. A sidebar site shows it at the foot of the sidebar. This topbar site shows it in the phone menu (narrow the window and open ☰). Click it to download every page again, past all caches. The label is translated with `last-updated-label`.

```yaml
last-updated: yes
last-updated-label:
  en: "Last updated"
  nb: "Sist oppdatert"
```

## Hosting on GitHub Pages

`mdcms build` writes an empty `.nojekyll` file, so GitHub Pages serves every file as it is. `404.html` finds the site folder (the folder with `config.yml`) and sends unknown URLs back to the renderer, on user sites, project sites and custom domains. One limit is still open: a deep link with two or more path segments on a project site shows "Page not available" (see `docs/knownbugs.md`).

## Layout widths

`nav-width` and `main-width` in `config.yml` set the navigation and text-column widths. They win over the values in `theme.yml`.

## Page-view logging

`log-url:` makes the renderer send one small JSON record per page view: time, site, page, folder, section, category, and a random session id that ends with the tab. The record holds no IP address, and the renderer sets no cookie. This sample site has logging off, because it has no receiver.

```yaml
log-url: "https://example.org/mdcms-log"
```

The repository has three receivers in `tools/`: a Python script that writes CSV, a Cloudflare Pages Function with D1, and a Google Apps Script that writes to a Sheet. Set or clear `log-url` with `mdcms config`, menu item *Page-view logging*.
