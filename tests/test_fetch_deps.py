"""mdcms fetch-deps: libraries and theme fonts copied into the site."""
import re
from html import unescape

from click.testing import CliRunner

import mdcms

FONT_CSS = (
    "@font-face { font-family: 'X'; "
    "src: url(https://fonts.bunny.net/x/files/x-latin-400-normal.woff2) format('woff2'), "
    "url(https://fonts.bunny.net/x/files/x-latin-400-normal.woff) format('woff'); }\n"
)


def fake_get(fetched):
    def get(url):
        fetched.append(url)
        if url.startswith("https://fonts.bunny.net/css"):
            return FONT_CSS.encode()
        return f"/*{url}*/".encode()
    return get


def fetch_deps(site):
    result = CliRunner().invoke(mdcms.cli, ["fetch-deps", "--path", str(site)])
    assert result.exit_code == 0, result.output
    return result


def test_fetch_deps_runs_and_leaves_no_cdn_library_urls(site, monkeypatch):
    # Regression: fetch-deps crashed with NameError (CDN_DEPS undefined).
    fetched = []
    monkeypatch.setattr(mdcms, "_http_get", fake_get(fetched))
    before = mdcms.vendor_urls((site / "index.html").read_text(encoding="utf-8"))
    assert len(before) == 7  # js-yaml, marked, 2 hljs styles, hljs, fuse, papaparse

    fetch_deps(site)
    html = (site / "index.html").read_text(encoding="utf-8")

    assert "cdn.jsdelivr.net" not in html
    for url in before:
        local = site / mdcms.VENDOR_DIR / url.rsplit("/", 1)[-1]
        assert local.read_bytes() == f"/*{url}*/".encode()


def test_fetch_deps_self_hosts_theme_fonts(site, monkeypatch):
    fetched = []
    monkeypatch.setattr(mdcms, "_http_get", fake_get(fetched))
    fetch_deps(site)
    html = (site / "index.html").read_text(encoding="utf-8")

    cfg = mdcms.read_config(site)
    expected = mdcms.webfont_urls(cfg, mdcms._read_theme_data(site, cfg))
    assert expected and expected[0].startswith("https://fonts.bunny.net/css?")
    link = re.search(r'<link rel="stylesheet" href="assets/fonts/web/fonts\.css" data-mdcms-fonts="([^"]*)">', html)
    # The renderer compares this attribute with the URLs it would request.
    assert link and unescape(link.group(1)) == " ".join(expected)

    font_dir = site / mdcms.WEBFONT_DIR
    css = (font_dir / "fonts.css").read_text(encoding="utf-8")
    assert "https://" not in css
    assert "url(x-latin-400-normal.woff2)" in css
    assert (font_dir / "x-latin-400-normal.woff2").is_file()
    # woff fallbacks are dropped, not downloaded.
    assert not (font_dir / "x-latin-400-normal.woff").exists()
    assert not [u for u in fetched if u.endswith(".woff")]


def test_fetch_deps_twice_keeps_one_font_link_and_clears_old_fonts(site, monkeypatch):
    monkeypatch.setattr(mdcms, "_http_get", fake_get([]))
    fetch_deps(site)
    stale = site / mdcms.WEBFONT_DIR / "old-theme.woff2"
    stale.write_bytes(b"old")
    fetch_deps(site)
    html = (site / "index.html").read_text(encoding="utf-8")
    assert html.count("data-mdcms-fonts=") == 1
    assert not stale.exists()


def test_bundle_of_fetch_deps_site_embeds_local_libraries(site, tmp_path, monkeypatch):
    # A bundle has no sibling files, so local library paths must be inlined.
    monkeypatch.setattr(mdcms, "_http_get", fake_get([]))
    fetch_deps(site)
    result = CliRunner().invoke(mdcms.cli, ["build", "--path", str(site)])
    assert result.exit_code == 0, result.output

    out = tmp_path / "bundle.html"
    mdcms.generate_bundle(site, mdcms.read_config(site), out, offline=False)
    html = out.read_text(encoding="utf-8-sig")
    assert '<script src="assets/required/vendors/' not in html
    assert 'href="assets/required/vendors/' not in html
    assert "data-mdcms-fonts=" not in html
    assert "/*https://cdn.jsdelivr.net/npm/fuse.js@7.0.0/dist/fuse.min.js*/" in html
