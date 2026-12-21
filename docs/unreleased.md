# Unreleased changes

Changes merged into `development` that have not yet been released to `main`.

---

- **Fixed:** `mdcms fetch-deps` works again (it crashed with `NameError`). It downloads the renderer's libraries into `assets/required/vendors/` and the theme's web fonts into `assets/fonts/web/`, and changes `index.html` to use them, so the site makes no requests to jsDelivr, Bunny Fonts or Google Fonts. Run it again after a font change or `mdcms update`.
