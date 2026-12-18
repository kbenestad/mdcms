# Unreleased changes

Changes merged into `development` that have not yet been released to `main`.

---

## New features

- `mdcms config` has a new menu item, **Page-view logging**. It turns `log-url:` on or off and sets the URL, so you do not have to edit `config.yml` by hand.
- Two new receivers for page-view logging that need no server of your own: a Cloudflare Pages Function that writes to D1 (`tools/cloudflare/`), and a Google Apps Script web app that writes to a Google Sheet (`tools/google-apps-script/`). Setup is in `docs/page-view-logging.md`, sections 10 and 11.
