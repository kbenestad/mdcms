# Known bugs

Every bug found in MD-CMS, open or fixed, with its symptom, root cause, and fix. Open bugs come first; fixed ones are kept below, grouped by the release that shipped the fix, so the history of what went wrong and why stays searchable.

**Keep this file current in the same commit as the change it describes:**

- **A bug is found** → add an entry under *Open bugs* with **Symptom**, **Root cause** (if known), and **Fix (not yet done)**.
- **A bug is fixed** → move its entry to *Fixed in development (not yet released)*, rewrite **Fix** to describe what actually changed, and add the matching line to `docs/unreleased.md`.
- **A release goes out** → retitle that section to *Fixed in vX.Y.Z* and open a fresh empty *Fixed in development* section above it, at the same time `docs/unreleased.md` is cleared.

---

## Open bugs

### The category selector shows when it offers only one choice

**Symptom:** On a site whose categories are all scoped (`section-id:`), pages outside those sections still show the category bar, with the default category as its only choice. Seen on the `tamarack-air` sample site: Home, Routes and Contact show "Showing: Overview" with nothing else to pick.

**Root cause:** `buildCategoryBar()` in `app/index.html` builds the bar whenever `categoriesUse` is on and `categoriesList` is not empty. It does not count how many categories the current page actually offers.

**Fix (not yet done):** Hide the bar (or leave it out) when the page offers only one category, and show it again on navigation to a page that offers more.

---

### A footnote marker inside an inline code span becomes a real footnote

**Symptom:** Writing the footnote syntax in an inline code span, for example `` `^[text]` `` to document it, does not show the code. The renderer replaces it with a footnote number and adds "text" to the footnote list. In a `mdcms table` cell the raw `<sup>` HTML shows inside the code span instead. Found while writing the showcase *What's new* table.

**Root cause:** `extractFootnotes()` in `app/index.html` runs on the raw markdown before `marked` parses it. It skips fenced code blocks only, not inline code spans.

**Fix (not yet done):** Make `extractFootnotes()` skip inline code spans (backtick runs of matching length) as well as fenced blocks. Until then, show the syntax in a fenced block (the showcase *Markdown extras* page does this).

### A per-category `ui-labels` map without the active category shows another language

**Symptom:** With `ui-labels: { recipe-ingredients: { nb: "Ingredienser" } }`, a reader in the `en` default category sees "Ingredienser", not the built-in "Ingredients". Any `ui-labels` key whose map leaves out the active category, the default category and `en` shows the first language in the map.

**Root cause:** `uiLabel()` in `app/index.html` falls back `v[activeCategory] || v[defaultCategoryCode] || v.en || Object.values(v)[0]`. The last step picks any listed language before the `DEFAULT_UI_LABELS` English text. The docs say a key you leave out keeps its English default; they do not say what a partial map does.

**Fix (not yet done):** Drop `Object.values(v)[0]` so a partial map falls back to `DEFAULT_UI_LABELS`, or document the current order. Decide which is intended first.

---

### Post-list "Go to page" box: number not centred

**Symptom:** In a post list with `paginate: yes`, the number in the page-jump box sits on the left instead of in the centre.

**Root cause:** The `.page-jump` rule in `app/index.html` says `text-align: centre;` (British spelling). CSS only knows `center`, so the browser drops the declaration.

**Fix (not yet done):** Change it to `text-align: center;`.

---

### A category switch forced by navigation leaves a stale `?cat=` in the URL

**Symptom:** When the renderer switches back to `default-category` by itself — because the active category has no variant for the page being opened, or because a scoped category's sections were left — the selector and the content update correctly, but the address bar keeps the old `?cat=<code>`. The page then shows English while the URL claims `?cat=beta`. Only visible when the navigation came from a hash change or the Back/Forward buttons; clicking a nav link rewrites the URL correctly. Copying such a URL hands someone a link whose `?cat=` does not match what they will see (they still get the right page — the same revert runs again on load — so this is a cosmetic and link-sharing defect, not a wrong-content one).

**Root cause:** `navigateTo()` in `app/index.html` takes `historyMode: 'none'` for popstate/hashchange navigations and deliberately skips all `history` writes, since the browser has already moved. Both auto-revert paths — the long-standing hidden-category one and the scoped-category one added in v0.10.0 — re-enter `navigateTo()` via `setActiveCategory(defaultCategoryCode, { history: historyMode })`, passing that same `'none'` through, so the branch that would strip `?cat=` never runs. Pre-existing: reproduced on the hidden-category path with no scoped category involved.

**Fix (not yet done):** In `navigateTo()`, when `historyMode === 'none'`, still `replaceState` if the computed URL differs from `window.location.href`. `replaceState` rewrites only the current history entry, so it does not add an entry or disturb Back/Forward. Worth a browser check on both revert paths and on ordinary Back/Forward between two categories.

---

### `mdcms view` misaligns the PATH column

**Symptom:** In the `mdcms view` site list, PATH is separated from STATUS by one space instead of starting at a fixed column, so paths do not line up (`v0.14.1      current /home/...`). Reported in issue #28.

**Root cause:** `view()` in `mdcms.py` pads `status_label` with `{status_label:<12}` after `click.style()` has wrapped it in ANSI colour codes. The codes count toward the 12-character width, so every label already exceeds it and gets no padding. The codes are invisible on a terminal and stripped when stdout is not a TTY, which leaves one space.

**Fix (not yet done):** Pad the plain status text first, then style it, e.g. `click.style(f"{'current':<12}", fg="green")`.

---

### `font-body: "system-ui:400"` requests a font from Bunny

**Symptom:** `docs/reference-theme.md` says `font-body: "system-ui:400"` makes no external request. It does: the browser requests `https://fonts.bunny.net/css?family=system-ui:400,400i,700,700i&display=swap` (HTTP 200, an empty stylesheet). `mdcms fetch-deps` downloads the same empty stylesheet.

**Root cause:** `parseFont()` in `app/index.html` (and `_bundle_parse_font_spec()` in `mdcms.py`) reads a two-part spec as `bunny:<name>:<weight>`, so `system-ui` becomes a Bunny family. Nothing treats `system-ui` as a system font.

**Fix (not yet done):** Treat a family named `system-ui` (and other generic CSS families) as local in both parsers: set the CSS variable, request nothing. Or change the documentation.

---

### `font-body` / `font-title` in `config.yml` are ignored when the theme sets a font

**Symptom:** Setting `font-body:` or `font-title:` in `config.yml` has no effect on a site whose theme file also sets that font. The starter `theme.yml` and the library themes set `font-body` and `font-heading`, so on a default site the `config.yml` values are never used. `docs/reference-config.md` says the opposite: "Values here apply on top of theme.yml." Reproduced: `config.yml` `font-body: "bunny:Lora:400"` with the starter theme gives `--font-body: "Noto Sans", …`.

**Root cause:** `loadFonts()` in `app/index.html` resolves each font as `src['font-body'] || config['font-body']` (and the same for heading and code), where `src` is the theme. The theme value wins whenever it is present; `config.yml` is only a fallback. Same class of defect as the `nav-width`/`main-width` bug fixed below, but in a different function.

**Fix (not yet done):** Decide which file wins. To match the documentation, reverse the precedence in `loadFonts()` to `config[...] || src[...]` for all three fonts (keep the `font-heading` / `font-title` alias), then re-sync every `sample-sites/*/index.html`. The alternative is to keep the code and change `docs/reference-config.md` to say `config.yml` fonts are a fallback only.

---

### A deep link on a GitHub Pages project site loads the wrong base path

**Symptom:** On a project site (`owner.github.io/repo/`), opening a section link such as `/repo/guides` directly, or refreshing it, shows "Page not available". The address bar changes to `/guides`, without `/repo/`. A route that matches no page (for example `/repo/no/such/page`) also shows "Page not available", and the address bar changes to `/no/such/page/#pages/<homepage>`. Reproduced locally with `404.html` redirects and `sample-sites/velox-docs` served under `/repo/`.

**Root cause:** `404.html` redirects to `<base>?_route=<route>`, where `<route>` is relative to the base. `initBasePath()` in `app/index.html` treats `_initialPathname` (the `_route` value) as if it were the full pathname. So it sets `basePath` from the route alone: `/` for `/guides`, and `/no/such/page/` for an unknown route. `navigateTo()` then calls `replaceState()` with that wrong path, and every relative fetch (`pages/*.md`) resolves against it and fails. User/org sites only work for one-segment routes because their base happens to be `/`.

**Fix (not yet done):** When `_route` is present, `_initialPathname` should join the redirect target's pathname with the route (`/repo/` + `guides`). Then `initBasePath()` sees the same path as a direct visit. For a route that matches no page, keep `basePath` at the redirect target and show the "Page not available" message (or the home page — decision pending).

---

### `mdcms upgrade` crashes with a traceback when the download stalls

**Symptom:** If `raw.githubusercontent.com` does not answer within 15 seconds, `mdcms upgrade` prints a Python traceback ending in `TimeoutError: The read operation timed out` and `[PYI-…:ERROR] Failed to execute script 'mdcms'`, instead of an error message. Reported on 14 December 2026 while downloading the 21 MB `.deb`. Not reproducible from a fast connection (the same file arrives in under a second), so the stall itself depends on the network; the crash does not.

**Root cause:** `_http_get()` uses `timeout=15` for every request, including the ~21 MB binary and `.deb` downloads. `upgrade()` catches only `urllib.error.URLError` around `_fetch_latest_version()`, and nothing around the downloads in `_upgrade_dpkg()` / `_upgrade_binary()`. A timeout while waiting for the response (`http.client` `_read_status`) is raised as a bare `TimeoutError`, which `urllib` does not wrap in `URLError`, so it escapes.

**Fix (not yet done):** Give `_http_get()` a `timeout` parameter and use a longer one (for example 60 s) for the binary and `.deb` downloads. Catch `OSError` (which covers `URLError`, `TimeoutError` and connection resets) and `http.client.HTTPException` around the downloads in `upgrade`, and raise a `click.ClickException` that says the download failed and names the manual `curl` + `dpkg -i` command. Binaries already in the field keep crashing; only versions that include the fix benefit.

---

## Fixed in development (not yet released)

_Nothing yet._

---

## Fixed in v0.18.1

### `mdcms fetch-deps` crashes immediately (`NameError`)

**Symptom:** Running `mdcms fetch-deps [name]` or `mdcms fetch-deps --path <path>` aborts with `NameError: name 'CDN_DEPS' is not defined`. The offline-bundling command is completely non-functional, so a site cannot host its libraries or theme fonts itself.

**Root cause:** `fetch_deps()` in `mdcms.py` references three names — `CDN_DEPS`, `_fetch_bunny_fonts()`, and `_patch_index_html()` — that are used but never defined anywhere in the module. They appear to have been dropped (or never landed) when the command was added. The renderer's `loadFonts()` also had a dead `link[data-mdcms-fonts]` early return that, had anything set it, would have skipped the `--font-*` CSS variables too.

**Fix:** `fetch_deps()` rewritten. `vendor_urls()` reads every CDN library URL from `index.html` (the `<head>` tags and the `LAZY_LIBS` table) instead of a hard-coded list; each is saved to `assets/required/vendors/` and its URL in `index.html` replaced by the local path. `webfont_urls()` (split out of `_bundle_offline_webfont_style()`, so the bundle and fetch-deps share it) gives the theme's font CSS URLs; `self_host_webfont_css()` downloads every woff2 they name into `assets/fonts/web/` (woff fallbacks dropped) and writes `fonts.css` with relative URLs. A `<link … data-mdcms-fonts="<CDN URLs>">` before `<!-- Libraries (CDN) -->` loads it. In `app/index.html`, `loadFonts()` collects its CDN URLs and appends them only when they differ from that attribute, so a font changed after fetch-deps still loads. A re-run clears `assets/fonts/web/` and replaces the link. `generate_bundle()` inlines local vendor files from disk (`_bundle_inline_local_vendors()`) and drops the font link. `mdcms update` warns that the new `index.html` uses the CDN again. Tests: `tests/test_fetch_deps.py`.

---

## Fixed in v0.18.0

### Italic and bold text used faked faces with Bunny Fonts

**Symptom:** On any site whose theme uses a Bunny font, `*emphasis*` rendered as the upright face slanted by the browser, and `**strong**` as the regular face smeared wider, unless the heading font happened to be the same family at 700. Most visible on `modern-philosophy` (500+ italic titles and terms) and `wandering-algorithm` (a novel): the slanted roman has none of the real italic's letterforms. Also no `font-display`, so text stayed invisible for up to 3 s on a slow connection while the font loaded.

**Root cause:** `loadFonts()` in `app/index.html` asked Bunny for exactly one weight per font (`Family:400`) and no italic. `_bundle_offline_webfont_style()` in `mdcms.py` built the same URL for `mdcms bundle --offline`. The theme format has room for only one weight per font, so a theme could not ask for more.

**Fix:** `loadFonts()` now requests, per family, the theme's weight and 700, each upright and italic (`Source+Serif+4:400,400i,700,700i`), merges body and heading when they share a family, and adds `&display=swap`. `bunny_fonts_url()` in `mdcms.py` builds the same URL for the offline bundle. Bunny skips styles a family lacks, and a browser downloads a face only when the page uses it, so pages without italics fetch nothing extra. An offline bundle does inline every face, so it grows. Regression test: `test_bunny_fonts_url_requests_italic_and_bold_faces`.

---

## Fixed in v0.16.0

### `mdcms config` corrupts list values in a category

**Symptom:** After adding, editing or removing a category in `mdcms config`, a category with `section-id: [wmls, api]` was written back as `section-id: "['wmls', 'api']"`. The renderer then read it as one section code with that literal text, so the scoped category was never offered.

**Root cause:** `_emit_value()` in `mdcms.py` turned every value into `str(v)`. For a Python list that is its repr, which then got quoted as a string.

**Fix:** `_emit_value()` now writes a list as a YAML flow list (`[wmls, api]`), each item quoted only when it needs it (e.g. `"no"`). Regression test: `test_rewriting_categories_keeps_list_values` in `tests/test_autoselect.py`.

---

### `<html lang>` is wrong for category pages and sticks after `language:` pages

**Symptom:** On a multi-language site, `<html lang>` stayed `en` on Norwegian, Vietnamese or Arabic pages, so screen readers read them with an English voice and browsers offered to translate them. After a page that set `language:` in its frontmatter, every later page kept that language.

**Root cause:** `renderPage` in `app/index.html` set `lang` only when the page had `language:` frontmatter, and never reset it.

**Fix:** `renderPage` now always sets `lang` to the page's `language:`, else the active category's first `lang:` tag (`activeCategoryLang()`), else the `lang` the page loaded with.

---

## Fixed in v0.15.0

### Callout icons were requested twice on every page load

**Symptom:** On a site whose theme sets a callout `icon:` to a stock name (e.g. `info`), the browser fetched `assets/icons/info.svg`, `warning.svg`, `success.svg` and `error.svg` twice on each first load.

**Root cause:** `boot()` in `app/index.html` builds its icon preload list from `CORE_ICONS` plus the theme's callout `icon:` overrides, so a name can appear twice. `loadIcon()` cached the finished SVG text, not the request, so two calls made before the first answer arrived each started a fetch.

**Fix:** `loadIcon()` now keeps the request promise per file name in `iconRequests`, so concurrent callers share one fetch.

---

### Last sidebar nav item hidden on mobile

**Symptom:** On a phone (reported on Android, Nokia X30, Titanium Browser), the last item in the sidebar nav could not be seen: scrolling the nav to the bottom left it under the browser's toolbar.

**Root cause:** `.layout-sidebar .sidebar` in `app/index.html` is `position: fixed` with `height: 100vh`. Mobile browsers define `100vh` as the viewport height with the toolbar hidden, so while the toolbar shows the sidebar is taller than the visible area and its bottom (the last nav item) sits off-screen, where no amount of scrolling inside the sidebar reaches it. The topbar layout's mobile nav panel was not affected: it already used `top`/`bottom` offsets.

**Fix:** `.layout-sidebar .sidebar` now uses `bottom: 0` instead of `height: 100vh`, so its height follows the visible viewport in every browser (no reliance on `dvh` support). Re-synced into all eight sample sites.

---

## Fixed in v0.14.1

### `mdcms upgrade` cannot read the version of a downloaded `.deb`

**Symptom:** On a `.deb` install (standalone Linux binary), `mdcms upgrade` prints `Warning: could not read the version of the downloaded file — installing it anyway.` and installs without the check. Seen 17 December 2026 upgrading v0.13.2 → v0.14.0. The install itself worked, but a stale `.deb` would also have been installed, so the v0.13.2 version check did not protect `.deb` installs.

**Root cause:** A PyInstaller binary sets `LD_LIBRARY_PATH` to its own extraction folder (`/tmp/_MEI…`), which holds an older bundled `liblzma.so.5`. `_check_download_version()` ran `dpkg-deb` with that environment, so `dpkg-deb` loaded the bundled library and exited with `version 'XZ_5.4' not found`. Its empty output looked like "version unknown". `dpkg -i` (when run as root without `sudo`) and `dpkg -S` inherited the same environment.

**Fix:** New `_system_env()` returns a copy of the environment with `LD_LIBRARY_PATH` restored from PyInstaller's `LD_LIBRARY_PATH_ORIG` (or removed) when frozen. `_check_download_version()`, the `dpkg -i` call in `_upgrade_dpkg()`, and `dpkg -S` in `_dpkg_owner_of()` pass `env=_system_env()`. Binaries already in the field keep the warning; only versions that include the fix benefit.

---

## Fixed in v0.13.2

### v0.12.0 and v0.13.0 binaries were never published; `mdcms upgrade` reinstalled 0.11.0

**Symptom:** After the v0.12.0 and v0.13.0 tags, `latest/` still held the v0.11.0 binaries and no GitHub release was created. `mdcms upgrade` printed `Latest version: v0.13.0`, then installed `mdcms (0.11.0) over (0.11.0)` and said `Upgraded to v0.13.0`. Seen 17 December 2026 on a Linux `.deb` install.

**Root cause:** The `macos-silicon` matrix entry in `.github/workflows/release.yml` ran on `macos-14`. GitHub retired that image on 2 November 2026, so the job was cancelled at once ("The configuration 'macos-14-arm64-us-default' is not supported"). `publish` has `needs: build`, so one cancelled matrix job skipped `publish` and `publish-intel`, and none of the four successful builds reached `latest/` or a release. The misleading `upgrade` message is the separate open bug *`mdcms upgrade` announces a version it then does not install*.

**Fix:** v0.13.1 moved the job to `macos-15`, but GitHub never acquired that arm64 job either ("not acquired by Runner of type hosted", capacity), so v0.13.1 also published nothing. The released v0.13.2 moved all macOS builds out of `release.yml` into `.github/workflows/macos.yml`: Intel and native Apple Silicon are separate jobs that start after each successful release run, retry every 6 hours for any missing binary, and can be run by hand. A missing Mac runner can no longer stop `publish`. (v0.13.3 was merged to `main` but tagged as v0.13.2, so no v0.13.3 exists.)

---

### `mdcms upgrade` announces a version it then does not install

**Symptom:** After `development` is merged to `main` but before the `v*` tag's release workflow has finished, `mdcms upgrade` prints `Latest version: v<new>` and then downloads and installs the **old** binary. Seen on 14 December 2026: v0.12.0 was merged to `main` but not tagged; a v0.11.0 install reported `Latest version: v0.12.0` and fetched `latest/linux/amd64/mdcms.deb`, which `dpkg-deb -f` shows is `Version: 0.11.0`. Had the download succeeded it would have reinstalled 0.11.0, and the next `mdcms upgrade` would offer v0.12.0 again. On Intel Macs the gap lasts until `publish-intel` runs, which can be hours.

**Root cause:** `_fetch_latest_version()` reads `CLI_VERSION` from `mdcms.py` on `main`, but `_upgrade_dpkg()` and `_upgrade_binary()` download from `latest/` on `main`. The two are written at different times: `mdcms.py` when `development` is merged, `latest/` by the tag workflow's `publish` / `publish-intel` jobs. Nothing ties the announced version to the file that is downloaded.

**Fix:** `_check_download_version()` reads the version of the downloaded file before anything is installed: `dpkg-deb -f <file> Version` for a `.deb` (`_upgrade_dpkg()`), and `<file> --version` for a standalone binary (`_upgrade_binary()`, which now writes the new binary next to the old one first and swaps it only after the check). If that version is not the announced one, the file is deleted, nothing is installed, and `upgrade` says that the release build has probably not been published yet. If the version cannot be read, it warns and installs as before. Seen again on 17 December 2026, when the v0.12.0 and v0.13.0 release runs had published nothing. The announced version still comes from `mdcms.py` on `main`; reading it from `latest/` (the other half of the original plan) is not done. Binaries already in the field keep the old behaviour; only v0.13.2 and later benefit.

---

## Fixed in v0.12.0

### Sites on GitHub Pages show "page not available" for every page

**Symptom:** A site deployed to GitHub Pages from a branch loads its homepage shell, but every content pane shows the "page not available" message. The same site works under `python3 -m http.server`. `/pages/home.md` returns 404, while `/pages/home.html` returns 200. Reported in #40.

**Root cause:** GitHub Pages runs Jekyll unless the site root holds a `.nojekyll` file. Every page mdcms generates starts with YAML front matter, so Jekyll renders it to `.html` and drops the `.md` the renderer fetches. `config.yml`, `nav.yml` and `search.json` have no front matter, so Jekyll copies them unchanged, which hid the cause.

**Fix:** `run_build()` in `mdcms.py` now creates an empty `.nojekyll` in the site root when none exists. `collect_site_files()` already skips dotfiles, so the file does not change the build id.

---

### Section links loop forever on user/org GitHub Pages sites

**Symptom:** On a user or organisation site (`owner.github.io`, no repository path), refreshing a section page or opening a shared link to one, such as `/wmls/standard`, redirects forever between `/wmls/?_route=...` URLs. Top-level paths such as `/home` work. Reported in #41.

**Root cause:** `app/404.html` decided the app base from path depth: on any `*.github.io` host with two or more path segments it took the first segment as a repository name. On a user/org site that first segment is part of the route, so it redirected to `/wmls/`, which also does not exist, and GitHub Pages served `404.html` again with the same result.

**Fix:** `app/404.html` no longer reads the hostname or counts segments. It probes each parent folder of the requested path, deepest first, with a `HEAD` request for `config.yml`, and uses the first folder that has one as the app base (falling back to `/`). This works for user/org sites, project sites and custom domains. The eight `sample-sites/*/404.html` copies are updated to match. `mdcms update` (`update()`) now also replaces the site's `404.html`, so existing sites pick up the fix. The loop is gone, but a two-segment route such as `/wmls/standard` then shows "Page not available" instead of the page: that remaining part is the open *deep link* bug above (`initBasePath()`). One-segment section URLs, which are the only kind the current renderer generates, load correctly.

---

### `nav-width` and `main-width` in `config.yml` are ignored

**Symptom:** Setting `nav-width:` (or `main-width:`) in `config.yml` does not change the sidebar width (or the content column width). The sidebar stays at the theme's value, normally `20em`. The same key in `theme.yml` works. `docs/reference-config.md` says the `config.yml` values "apply on top of theme.yml".

**Root cause:** At start-up `app/index.html` runs `if (activeThemePath) applyThemeYml(themeConfig); else applyConfigTheme();`. Only `applyConfigTheme()` read `config['main-width']` and `config['nav-width']`, and it runs only when `config.yml` has no `theme:` key. The starter `config.yml` sets `theme: theme.yml`, so on a normal site the two keys were never read.

**Fix:** The two `setProperty('--main-width' / '--nav-width', …)` lines moved out of `applyConfigTheme()` to directly after the `applyThemeYml()` / `applyConfigTheme()` branch in the start-up code, so they run in both cases and after the theme. `config.yml` now overrides `theme.yml`; `theme.yml` is the fallback; the CSS default `20em` / `80em` is the last fallback. Checked in a browser for all four theme / no-theme × key / no-key combinations. The eight `sample-sites/*/index.html` copies were re-synced.

---

### A PWA site never served updated content to its readers

**Symptom:** With `pwa: yes`, a visitor who had been to the site before kept seeing the version of every page they saw the first time. Rebuilding and redeploying changed nothing for them: edited pages showed their old text, new pages 404'd or were missing from the nav, and a plain reload did not help. Only clearing site data or unregistering the service worker by hand brought the site up to date. Readers on a desktop browser were affected exactly as much as readers who had installed the PWA — "PWA enabled" effectively froze the site for everyone who had already loaded it once.

**Root cause:** Four independent faults in `generate_pwa()` in `mdcms.py`, each enough on its own to stop updates.

1. *The cache name did not depend on the content.* `cache_hash` was `hash(tuple(sorted(precache)))` — a hash of the sorted **file list**. Editing a page without adding or removing a file left the list identical, so `service-worker.js` was byte-identical, so the browser saw no new worker and never reinstalled. (The same expression was also wrong in the other direction: Python salts `hash()` of a string per process, so the name *did* change on every build when nothing had changed at all, contradicting the `# deterministic` comment and causing pointless full-cache wipes.)
2. *The precache was all-or-nothing.* `cache.addAll(PRECACHE_URLS)` rejects as a unit. One unfetchable entry — a 404, a `.DS_Store` the host won't serve, a missing `search.json`, a flaky asset — failed the whole `install`, so the new worker never activated and the previous one kept serving the previous content indefinitely, with nothing logged and nothing shown to the reader.
3. *Nothing was ever revalidated.* The fetch handler was `caches.match(request).then(cached => cached || fetch(request))` — pure cache-first with no write-back. A cached `index.html`, `nav.yml`, `search.json` or `.md` was returned unchanged forever; the only way a cached entry could change was a full reinstall, which fault 1 and 2 prevented.
4. *An open page was never told anything.* The registration in `app/index.html` called `register()` and nothing else — no `update()`, no `updatefound` handling. The renderer is a hash/push-state SPA, so a reader with the tab open triggers no navigation and the browser never even checks for a new worker.

**Fix:** The worker is now generated from `_SERVICE_WORKER_JS` and versioned by `compute_build_id()` — a SHA-256 over the path *and bytes* of every file `collect_site_files()` lists, so the worker script changes when and only when the site's content changes. `fillCache()` replaces `cache.addAll()`, caching each URL independently and reporting what failed instead of aborting the install, and `collect_site_files()` only lists files that exist and skips dotfiles and OS droppings (`_is_ignored_site_file()`). Content (`.md`, `.yml`, `.json`, `.html`) and navigations are served by `networkFirst()` — network with cache fallback, revalidated with `cache: 'no-cache'` so a host's own `Cache-Control` (GitHub Pages sends `max-age=600`) cannot answer with content the server has replaced — while binary assets stay cache-first. `run_build()` writes `site-version.json` via `write_site_version()` (build id + build time, excluded from the precache list and from the worker's fetch handling), and `initUpdateChecks()`/`checkForUpdate()` in `app/index.html` poll it on load, on tab focus, on `online`, and every 15 minutes, pulling the new worker and reloading once per build id when the hash changes.

---

### Turning `pwa: no` back off left the old caches in place

**Symptom:** Switching a site from `pwa: yes` to `pwa: no` and rebuilding unregistered the service worker, but the content it had cached stayed in the browser's CacheStorage.

**Root cause:** `cleanup_pwa()`'s stub worker called `self.registration.unregister()` and nothing else. Unregistering stops a worker from controlling future loads; it does not delete the caches it created.

**Fix:** The stub now deletes every cache whose name starts with `mdcms-` before unregistering, and navigates any window it still controls so the reader lands on uncached content immediately rather than at the next manual reload.

---

## Fixed in v0.11.0

### A markdown table with an empty header row still renders an empty header

**Symptom:** A table written with a blank header row — `|||` followed by the `|---|---|` separator — renders with an empty grey header band above the first data row, instead of as a plain two-column grid of key/value rows. There is no markdown way to write a headerless table, since GFM requires the header row.

**Root cause:** GFM tables always have a header row, so `marked` always emits a `<thead>` for one — blank cells included. `renderMarkdown()` in `app/index.html` passed that output straight through, and `.md-content th` styles the empty cells as a visible header band.

**Fix:** `stripEmptyTableHead()` in `app/index.html` removes a `<thead>` whose every `<th>` is empty (`EMPTY_TABLE_HEAD_RE`) from the parsed HTML, leaving `<tbody>` alone. Applied to both `marked.parse()` call sites — `renderMarkdown()` and the callout body renderer. A header row with at least one non-empty cell is untouched.

---

## Fixed in v0.9.0

### A missing icon file renders `[missing: foo.svg]` text inside the button

**Symptom:** A UI control — the sidebar panel-close button, the theme toggle, a nav section chevron — shows bracketed placeholder text where its glyph should be, which reads as a rendering bug rather than as a missing file.

**Root cause:** When `loadIcon()` cannot fetch an icon, `iconEl()` falls back to an `<img>` pointing at the same path with `alt="[missing: <filename>.svg]"`. Browsers render a broken image's `alt` text, so the placeholder string is drawn inside the button — typically a 2rem box, so it also overflows or clips. The `alt` was meant as a developer hint, but it surfaces in the UI of every visitor rather than to the person who can fix it.

**Fix:** `iconEl()` now emits the fallback `<img>` with `alt=""`, so a genuinely missing file renders as empty space instead of text, and logs `[mdcms] icon not found: assets/icons/<filename>` to the console once per icon (tracked in a `warnedIcons` set) so the diagnostic is still available where it is useful. The `<img>` itself is kept: when the preload fetch failed but the file exists, it still displays.

---

### Code-fence copy button renders `[missing: content_copy.svg]` instead of an icon

**Symptom:** On a site running the new renderer, the copy button in the corner of a code fence shows broken-image placeholder text rather than a copy glyph. `mdcms build` on such a site also prints `Warning: could not download icon 'content_copy.svg'`.

**Root cause:** The copy button was first built on the shared icon system, with `content_copy` and `check` added to `CORE_ICONS`. Those two `.svg` files only existed on `development`, but `sync_icons()` downloads from `TEMPLATE_BASE_URL`, which points at `main` — so for anyone not running the CLI from a repo checkout (where `_local_repo_root()` short-circuits the download) the fetch 404s and the files never land in `assets/icons/`. `iconEl()` then falls back to an `<img>` whose `alt` is the `[missing: …]` text. The same gap would reopen for any site that picks up a new `index.html` via `mdcms update` without running `mdcms build` afterwards, since `update` does not sync icons.

**Fix:** The copy button no longer uses the icon system. Its two glyphs are inlined in `app/index.html` as the `COPY_SVG` and `CHECK_SVG` constants — the pattern the accordion chevron (`CHEVRON_SVG`) and the scroll-top arrow already use — so the button is self-contained in the renderer and cannot render a placeholder. `content_copy`/`check` were removed from `CORE_ICONS` in both `mdcms.py` and `index.html`, and the two `.svg` files were dropped from `app/assets/icons/` and the sample sites, leaving the icon pack and `app/mdcms.json` exactly as they were before the feature. Both names were added to `LEGACY_ICONS` so `mdcms build` sweeps them out of any site that built against the interim version — unless the site references one by name (e.g. as `categories-selecticon`), in which case it counts as a custom icon and is kept.

---

## Fixed in v0.8.3

### `mdcms register` aborts with HTTP 404 on every new site

**Symptom:** `mdcms register <name>` printed the first few template files and then died with `Error: Download failed: HTTP Error 404: Not Found`, stopping at `assets/icons/dangerous.svg`. No site was registered and the target directory was left half-populated. Every new site was affected, on every platform.

**Root cause:** `app/mdcms.json` — the manifest `register` downloads the starter template by, read straight off `main` — had drifted from the actual contents of `app/`. It is a checked-in static list, and nothing regenerated it when the template's file list changed: it still named the six icons dropped when the stock pack was trimmed (`dangerous`, `exclamation`, `history`, `mobile_arrow_down`, `report`, `text_compare`) and was missing the four panel icons added since (`left_panel_close`, `left_panel_open`, `right_panel_close`, `right_panel_open`). `_apply_manifest()` fetched every listed file with no tolerance for one being absent, so the first dead entry aborted the whole download — and had the download survived, the new site would have been missing the panel-toggle icons the renderer lists in `CORE_ICONS`.

**Fix:** Three parts. `app/mdcms.json` was regenerated from the real `app/` tree. The release workflow's `publish` job now regenerates it (via `generate_site_manifest()`) and commits it alongside the version bump, so it cannot go stale again. And `_apply_manifest()` no longer treats a missing file as fatal: an entry that 404s is skipped, the skipped names are reported in a warning at the end, and the site is still created. `index.html` and `config.yml` (`ESSENTIAL_TEMPLATE_FILES`) remain fatal, as do network errors and any non-404 HTTP status.

---

## Fixed in v0.8.2

### `mdcms build` writes an unparseable `nav.yml` for some page titles

**Symptom:** After a build, the site's navigation stops working entirely and `mdcms config` reports no sections. Editing sections through `mdcms config` appears to do nothing — or worse, silently throws away every section and page already in `nav.yml`.

**Root cause:** `_emit_value()` — the scalar emitter behind `generate_nav_yml()` — quoted a value only when it was empty, contained `:`, `"`, `'` or `#`, or spelled `true`/`false`/`null`, and when quoting it escaped `"` but not `\`. Two failure modes followed:

- A title containing a backslash (e.g. `C:\Users\me — setup`) was quoted because of the colon, but the backslash was left as-is, producing `"C:\Users\me — setup"` — an invalid YAML escape sequence, so the whole file failed to parse.
- A title starting with a YAML indicator character (`[2026] Roadmap`, `- dash lead`, `@handle`, `%share`) was emitted bare and parsed back as a flow sequence, a block sequence, or a parse error rather than as a string. Purely numeric titles (`2026`) and YAML 1.1 booleans (`yes`, `on`) came back as an int/bool.

Once `nav.yml` was unparseable, the renderer's js-yaml load failed and the nav went blank, which is what "the build stopped working" looks like from the browser.

**Fix:** `_emit_value()` now escapes backslashes, quotes, and control characters, and decides whether quoting is needed by round-tripping the string through the parser — anything that fails to parse or comes back as a different value (or a different type) is double-quoted. `_emit_code()` shares the same logic. Values that were already emitted bare are unchanged, so existing `nav.yml` files do not churn.

---

### `mdcms config` silently deletes `nav.yml` contents when the file is unparseable

**Symptom:** Adding a section, changing a sort order, or setting a parent through `mdcms config` → Manage sections wiped every other section and every page entry out of `nav.yml`, leaving only the section just edited. The menu had shown "(none yet)" beforehand, with no indication anything was wrong.

**Root cause:** The section editors read the file with `read_nav_yml()`, which deliberately degrades to an empty nav on a parse error so `mdcms build` can recover (it regenerates page entries from disk anyway). The editors do not regenerate anything — they write back what they read — so an empty read plus a save meant deletion. The `warning` field `read_nav_yml()` returns for exactly this case was never surfaced.

**Fix:** Added `read_nav_yml_for_edit()`, which raises instead of returning an empty nav, and switched every section editor to it. `mdcms config`'s summary now prints `sections: unreadable — <reason>` rather than `sections: 0`, and the Manage sections menu reports the error and returns instead of offering to edit a file it cannot read.

---

### A page's frontmatter `sort:` is ignored once it is in `nav.yml`

**Symptom:** Changing a page's `sort:` — in the markdown file or through `mdcms config` → Manage pages → Edit a page — and rebuilding left the page exactly where it was in the nav. The frontmatter showed the new value; `nav.yml` kept the old one indefinitely.

**Root cause:** `build_page_nav()` computed `sort = existing.get("sort") or primary.get("sort") or 100`, preferring whatever was already in `nav.yml`. Since the first build writes the frontmatter value there, that value was pinned forever. This contradicts `docs/reference-nav.md`, which states that page `title`, `sort` and `section-id` "are always taken from frontmatter".

**Fix:** The order is reversed — `primary.get("sort") or existing.get("sort") or 100`. The `nav.yml` value now only applies to pages that declare no `sort:` at all.

---

## Fixed in v0.6.7

### Category-variant pages fail to load on servers with SPA routing

**Symptom:** On Cloudflare Pages (and any other server configured to serve `index.html` with HTTP 200 for missing paths), clicking a nav item whose page only exists as a category-variant file (e.g. `page.current.md`, no plain `page.md`) showed garbled content — the raw HTML of `index.html` rendered as markdown, with the site's `<title>` text visible in the content area.

**Root cause:** `fetchPageFile` tried the base filename (`pages/page.md`) first. Servers with SPA routing return this with HTTP 200 (serving `index.html`), so `r.ok` was true and the function returned without trying the actual variant file (`pages/page.current.md`).

**Fix:** `fetchPageFile` now checks the `Content-Type` response header and skips any response with `text/html`, continuing to the next candidate URL.

---

### Stale service worker not removed when `pwa: no`

**Symptom:** After changing a site from `pwa: yes` to `pwa: no` and rebuilding, the old service worker remained active in browsers that had previously visited the site. Cached responses from the old build continued to be served.

**Root cause:** `mdcms build` stopped generating PWA files when `pwa: no`, but `index.html` unconditionally registers `service-worker.js` on every page load. With no new SW to replace it, the old worker stayed installed indefinitely.

**Fix:** `mdcms build` now writes a self-unregistering stub `service-worker.js` when `pwa: no`. On the visitor's next visit, the browser installs the stub which immediately calls `self.registration.unregister()`, evicting the stale worker. `manifest.json` is also deleted if present.

---

### `config.yml` YAML parse errors were silently swallowed

**Symptom:** A malformed `config.yml` (e.g. a stray tab character, which YAML forbids as a token starter) caused `read_config` to catch the `YAMLError` and return an empty dict. The build would proceed with no config — categories disabled, no default category code — producing a `nav.yml` that omitted `variants` fields and listed category variant files (e.g. `page.current.md`) as plain pages. Pages with category variants would not appear in the sidebar.

**Root cause:** `read_config` caught `(OSError, yaml.YAMLError)` in a single block and silently returned `{}` on any error.

**Fix:** `read_config` now raises `click.ClickException` on both `OSError` and `yaml.YAMLError`, aborting the build with a descriptive error message instead of continuing with an empty config.
