"""Rules from CLAUDE.md that have broken releases before. Each test names the rule."""
import re
import shutil
import subprocess
import sys

import yaml

import mdcms
from conftest import REPO

SAMPLE_SITES = sorted(
    p.name for p in (REPO / "sample-sites").iterdir() if (p / "index.html").is_file()
)
TITLE_RE = re.compile(r"<title>.*?</title>")


def test_cli_version_matches_pyproject_and_banner():
    pyproject = (REPO / "pyproject.toml").read_text(encoding="utf-8")
    assert f'version = "{mdcms.CLI_VERSION}"' in pyproject
    banner = mdcms.VERSION_LINE_RE.search((REPO / "mdcms.py").read_text(encoding="utf-8")).group(1)
    assert banner == mdcms.CLI_VERSION


def test_template_manifest_lists_exactly_the_app_files():
    # A stale app/mdcms.json 404s mid-download and aborts `mdcms register`.
    # Fix: python3 -c "import pathlib, mdcms; mdcms.generate_site_manifest(pathlib.Path('app'))"
    import json
    app = REPO / "app"
    listed = set(json.loads((app / "mdcms.json").read_text(encoding="utf-8"))["files"])
    on_disk = {
        str(p.relative_to(app)).replace("\\", "/")
        for p in app.rglob("*")
        if p.is_file() and not any(part.startswith(".") for part in p.relative_to(app).parts)
    } - {"mdcms.json"}
    assert listed == on_disk


def test_sample_sites_carry_the_current_renderer():
    # Every app/index.html change must be copied to each sample site (title kept).
    canonical = TITLE_RE.sub("", (REPO / "app" / "index.html").read_text(encoding="utf-8"))
    stale = [
        name for name in SAMPLE_SITES
        if TITLE_RE.sub("", (REPO / "sample-sites" / name / "index.html").read_text(encoding="utf-8")) != canonical
    ]
    assert not stale, f"re-copy app/index.html into: {stale}"


def test_core_icons_match_between_cli_and_renderer():
    html = (REPO / "app" / "index.html").read_text(encoding="utf-8")
    js = re.search(r"const CORE_ICONS = \[([^\]]*)\]", html).group(1)
    assert set(re.findall(r"'([^']+)'", js)) == set(mdcms.CORE_ICONS)


def test_core_icons_ship_with_the_template():
    icons = REPO / "app" / "assets" / "icons"
    assert all((icons / f"{n}.svg").is_file() for n in mdcms.CORE_ICONS)


def test_release_workflow_has_no_macos_job():
    # One cancelled macOS runner skipped `publish` for every platform (v0.12.0-v0.13.1).
    wf = yaml.safe_load((REPO / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8"))
    runners = [str(job.get("runs-on", "")) for job in wf["jobs"].values()]
    for job in wf["jobs"].values():
        for entry in job.get("strategy", {}).get("matrix", {}).get("include", []):
            runners.append(str(entry.get("runner", "")))
    assert not [r for r in runners if "macos" in r.lower()]


def test_release_builds_wait_for_the_tests():
    wf = yaml.safe_load((REPO / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8"))
    assert wf["jobs"]["test"]["uses"] == "./.github/workflows/tests.yml"
    assert wf["jobs"]["build"]["needs"] == "test"


def test_bump_version_script_updates_every_carrier(tmp_path):
    for rel in ("scripts/bump_version.py", "mdcms.py", "pyproject.toml", "app/config.yml", "app/index.html"):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(REPO / rel, tmp_path / rel)
    subprocess.run(
        [sys.executable, str(tmp_path / "scripts" / "bump_version.py"), "v9.8.7-beta.1", "--date", "1 January 2030"],
        check=True, capture_output=True,
    )
    banner = "CURRENT VERSION: 9.8.7 - 1 January 2030"
    for rel in ("mdcms.py", "app/config.yml", "app/index.html"):
        assert banner in (tmp_path / rel).read_text(encoding="utf-8"), rel
    py = (tmp_path / "mdcms.py").read_text(encoding="utf-8")
    assert 'CLI_VERSION = "9.8.7"' in py
    assert 'CLI_RELEASE_DATE = "1 January 2030"' in py
    assert 'version = "9.8.7"' in (tmp_path / "pyproject.toml").read_text(encoding="utf-8")
