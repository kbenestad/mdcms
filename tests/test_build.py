"""End-to-end builds of real site trees (the starter template and the sample sites)."""
import json
import shutil

import pytest
import yaml
from click.testing import CliRunner

import mdcms
from conftest import REPO

SAMPLE_SITES = sorted(
    p.name for p in (REPO / "sample-sites").iterdir() if (p / "config.yml").is_file()
)


def build(path):
    result = CliRunner().invoke(mdcms.cli, ["build", "--path", str(path)])
    assert result.exit_code == 0, result.output
    return result


def build_id(path):
    return json.loads((path / "site-version.json").read_text(encoding="utf-8"))["build"]


def test_build_writes_generated_files(site):
    build(site)
    nav = yaml.safe_load((site / "nav.yml").read_text(encoding="utf-8"))
    files = {p["file"] for p in nav["pages"]}
    assert "pages/about.md" in files
    search = json.loads((site / "search.json").read_text(encoding="utf-8"))
    assert any(entry.get("title") == "About" for entry in search)
    assert (site / ".nojekyll").exists()


def test_build_id_is_stable_when_nothing_changes(site):
    build(site)
    first = build_id(site)
    build(site)
    assert build_id(site) == first


def test_build_id_changes_when_a_page_is_edited(site):
    # Regression: before v0.12.0 the id hashed only the file list, so editing a
    # page left the service worker byte-identical and PWA sites never updated.
    build(site)
    first = build_id(site)
    page = site / "pages" / "about.md"
    page.write_text(page.read_text(encoding="utf-8") + "\nOne more line.\n", encoding="utf-8")
    build(site)
    assert build_id(site) != first


def test_pwa_worker_uses_build_id_and_skips_version_probe(site):
    build(site)
    worker = (site / "service-worker.js").read_text(encoding="utf-8")
    assert f"const BUILD_ID = '{build_id(site)}';" in worker
    precache = worker.split("const PRECACHE_URLS = ", 1)[1].split("];", 1)[0]
    assert "site-version.json" not in precache


def test_pwa_files_removed_when_pwa_turned_off(site):
    build(site)
    mdcms.set_config_keys(site, {"pwa": "no"})
    build(site)
    # The worker is replaced by a stub that unregisters itself, not deleted.
    assert "unregister" in (site / "service-worker.js").read_text(encoding="utf-8")
    assert "PRECACHE_URLS" not in (site / "service-worker.js").read_text(encoding="utf-8")
    assert not (site / "manifest.json").exists()


def test_draft_page_is_left_out(site):
    (site / "pages" / "secret.md").write_text("---\ntitle: Secret\ndraft: true\n---\nHidden.\n", encoding="utf-8")
    build(site)
    assert "Secret" not in (site / "nav.yml").read_text(encoding="utf-8")
    assert "Secret" not in (site / "search.json").read_text(encoding="utf-8")


def test_category_variants_and_date_categories(site):
    with (site / "config.yml").open("a", encoding="utf-8") as f:
        f.write(
            "\ncategories-use: yes\ncategories-dates: yes\n"
            "default-category:\n  code: en\n  name: English\n"
            "categories:\n  - code: nb\n    name: Norsk\n"
        )
    (site / "pages" / "about.nb.md").write_text("---\ntitle: Om\n---\nNorsk.\n", encoding="utf-8")
    (site / "pages" / "about.20260101.md").write_text("---\ntitle: About (old)\n---\nOld.\n", encoding="utf-8")
    (site / "pages" / "about.20260704.md").write_text("---\ntitle: About (new)\n---\nNew.\n", encoding="utf-8")
    build(site)
    nav = yaml.safe_load((site / "nav.yml").read_text(encoding="utf-8"))
    assert nav["date-categories"] == ["20260704", "20260101"]  # newest first
    abouts = [p for p in nav["pages"] if p["file"].startswith("pages/about")]
    assert len(abouts) == 1  # variants collapse into one nav entry


def test_build_refuses_a_folder_that_is_not_a_site(tmp_path):
    (tmp_path / "pages").mkdir()
    result = CliRunner().invoke(mdcms.cli, ["build", "--path", str(tmp_path)])
    assert result.exit_code != 0
    assert "version marker" in result.output


def test_build_writes_a_manifest_that_matches_the_tree(site):
    build(site)
    manifest = json.loads((site / "mdcms.json").read_text(encoding="utf-8"))
    on_disk = {
        str(p.relative_to(site)).replace("\\", "/")
        for p in site.rglob("*")
        if p.is_file() and not any(part.startswith(".") for part in p.relative_to(site).parts)
    } - {"mdcms.json"}
    assert set(manifest["files"]) == on_disk


@pytest.mark.parametrize("name", SAMPLE_SITES)
def test_sample_site_builds(tmp_path, name):
    dest = tmp_path / name
    shutil.copytree(REPO / "sample-sites" / name, dest)
    build(dest)
    yaml.safe_load((dest / "nav.yml").read_text(encoding="utf-8"))
    json.loads((dest / "search.json").read_text(encoding="utf-8"))


def test_recipe_translations_are_listed_in_nav(site):
    with (site / "config.yml").open("a", encoding="utf-8") as f:
        f.write(
            "\ncategories-use: yes\n"
            "default-category:\n  code: en\n  name: English\n"
            "categories:\n  - code: nb\n    name: Norsk\n  - code: de\n    name: Deutsch\n"
        )
    (site / "pages" / "soup.md").write_text(
        "---\ntitle: Soup\n---\nNote: not a translation.\n\n"
        "```mdcms recipe\nserves: 2\nLeek;1;stick;sticks\nnb: Purre;stang;stenger\nxx: unknown code\n```\n",
        encoding="utf-8")
    # A de variant file exists, so de is a variant, not a translation.
    (site / "pages" / "soup.de.md").write_text(
        "---\ntitle: Suppe\n---\n```mdcms\nrecipe\nLauch;1\nde: Lauch\n```\n", encoding="utf-8")
    build(site)
    nav = yaml.safe_load((site / "nav.yml").read_text(encoding="utf-8"))
    soup = next(p for p in nav["pages"] if p["file"] == "pages/soup.md")
    assert soup["translations"] == ["nb"]
    assert "de" in soup["variants"]
