"""mdcms bundle: what ends up inside the single HTML file."""
import re

from click.testing import CliRunner

import mdcms


def build(path):
    result = CliRunner().invoke(mdcms.cli, ["build", "--path", str(path)])
    assert result.exit_code == 0, result.output


def test_offline_bundle_inlines_on_demand_libraries(site, tmp_path, monkeypatch):
    # The renderer loads highlight.js, fuse.js and papaparse on demand, so they
    # are not <script> tags. --offline must still embed them, or a bundle opened
    # with no network has no search, no code colours and no tables.
    fetched = []

    def fake_get(url):
        fetched.append(url)
        return f"/*lib {url}*/".encode()

    monkeypatch.setattr(mdcms, "_http_get", fake_get)
    build(site)
    out = tmp_path / "bundle.html"
    warnings = mdcms.generate_bundle(site, mdcms.read_config(site), out, offline=True)
    html = out.read_text(encoding="utf-8-sig")

    lazy = re.findall(r"'(https://[^']+)'", mdcms._LAZY_LIBS_RE.search(html).group(1))
    assert len(lazy) == 3
    for url in lazy:
        assert url in fetched
        assert f"<script>/*lib {url}*/</script>" in html
    assert not [w for w in warnings if "failed to download" in w]
