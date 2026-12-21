"""categories-autoselect and the per-category `lang:` key."""
import click
import pytest
import yaml
from click.testing import CliRunner

import mdcms

CATEGORIES = """
categories-use: yes
default-category:
  code: en
  name: English
categories:
  - code: vi
    name: Tiếng Việt
  - code: nb
    name: Norsk
  - code: staff
    name: Staff
    section-id: [intranet, hr]
"""


@pytest.fixture
def cat_site(site):
    cfg = site / "config.yml"
    cfg.write_text(cfg.read_text(encoding="utf-8") + CATEGORIES, encoding="utf-8")
    return site


def run(fn, site, text):
    """Run an interactive helper with `text` typed at its prompts."""
    cmd = click.command()(lambda: fn(site))
    return CliRunner().invoke(cmd, [], input=text)


@pytest.mark.parametrize("tag, ok", [
    ("vi", True), ("zh-Hant", True), ("pt-BR", True), ("es-419", True),
    ("sl-rozaj", True), ("nb", True),
    ("vietnamese", False), ("zh_TW", False), ("e", False), ("", False),
])
def test_lang_tag_re(tag, ok):
    assert bool(mdcms.LANG_TAG_RE.match(tag)) is ok


@pytest.mark.parametrize("raw, expected", [
    ("vi", ["vi"]), ("nb, no ,nn", ["nb", "no", "nn"]), (["nb", "no"], ["nb", "no"]), (None, []),
])
def test_category_lang_tags(raw, expected):
    assert mdcms.category_lang_tags({"code": "x", "lang": raw}) == expected


def test_no_warnings_when_autoselect_off():
    assert mdcms.autoselect_warnings({"categories-autoselect": "no", "categories": [{"code": "a", "lang": "bad_tag"}]}) == []


def test_autoselect_warnings():
    cfg = yaml.safe_load("""
categories-autoselect: yes
default-category: {code: en, lang: en}
categories:
  - {code: vi, lang: vietnamese}
  - {code: nb, lang: [nb, no]}
  - {code: no2, lang: no}
  - {code: staff, lang: en-GB, section-id: hr}
""")
    text = "\n".join(mdcms.autoselect_warnings(cfg))
    assert "'vi' has lang ['vietnamese']" in text
    assert "lang 'no' is on both 'nb' and 'no2'" in text
    assert "'staff' has lang: and section-id:" in text


def test_autoselect_without_any_lang_warns():
    cfg = {"categories-autoselect": "yes", "default-category": {"code": "en"}}
    assert "no category has a lang: tag" in mdcms.autoselect_warnings(cfg)[0]


def test_emit_value_list():
    assert mdcms._emit_value(["nb", "no"]) == '[nb, "no"]'  # "no" quoted: PyYAML reads bare no as False


def test_rewriting_categories_keeps_list_values(cat_site):
    # Regression: a list value (section-id: [a, b]) was written back as "['a', 'b']".
    cats = mdcms.read_config(cat_site)["categories"]
    mdcms.write_categories_list(cat_site, cats)
    staff = mdcms.read_config(cat_site)["categories"][2]
    assert staff["section-id"] == ["intranet", "hr"]


def test_set_autoselect_flag(cat_site):
    r = CliRunner().invoke(mdcms.cli, ["config", "--path", str(cat_site), "--set", "categories-autoselect=yes"])
    assert r.exit_code == 0, r.output
    assert mdcms.read_config(cat_site)["categories-autoselect"] is True
    r = CliRunner().invoke(mdcms.cli, ["config", "--path", str(cat_site), "--set", "categories-autoselect=maybe"])
    assert r.exit_code != 0


def test_toggle_walks_categories_without_lang(cat_site):
    # en: accept suggested "en"; vi: accept "vi"; nb: type three tags. staff is scoped: skipped.
    r = run(mdcms._toggle_categories_autoselect, cat_site, "y\n\n\nnb, no, nn\n")
    assert r.exit_code == 0, r.output
    cfg = mdcms.read_config(cat_site)
    assert cfg["categories-autoselect"] is True
    assert cfg["default-category"]["lang"] == "en"
    by_code = {c["code"]: c for c in cfg["categories"]}
    assert by_code["vi"]["lang"] == "vi"
    assert by_code["nb"]["lang"] == ["nb", "no", "nn"]
    assert "lang" not in by_code["staff"]
    assert by_code["staff"]["section-id"] == ["intranet", "hr"]


def test_lang_prompt_rejects_bad_tag_and_dash_clears():
    entry = {"code": "vi", "lang": "vi"}
    cmd = click.command()(lambda: mdcms._prompt_category_lang(entry))
    r = CliRunner().invoke(cmd, [], input="viet nam\n-\n")
    assert r.exit_code == 0, r.output
    assert "Not a valid language tag" in r.output
    assert "lang" not in entry


def test_build_reports_autoselect_warnings(cat_site):
    cfg = cat_site / "config.yml"
    cfg.write_text(cfg.read_text(encoding="utf-8") + "categories-autoselect: yes\n", encoding="utf-8")
    r = CliRunner().invoke(mdcms.cli, ["build", "--path", str(cat_site)])
    assert r.exit_code == 0, r.output
    assert "no category has a lang: tag" in r.output


def test_update_offers_autoselect_key(site):
    template = (mdcms.Path(__file__).parent.parent / "app" / "config.yml").read_text(encoding="utf-8")
    cfg = site / "config.yml"
    lines = [ln for ln in cfg.read_text(encoding="utf-8").split("\n") if "categories-autoselect" not in ln]
    cfg.write_text("\n".join(lines), encoding="utf-8")
    assert "categories-autoselect" in mdcms.sync_config_keys(site, template)


@pytest.mark.parametrize("snippet, expected", [
    ("lang: no", ["no"]),
    ("lang: [nb, no, nn]", ["nb", "no", "nn"]),
])
def test_bare_no_is_norwegian_not_false(snippet, expected):
    # PyYAML parses an unquoted `no` as False; the renderer's js-yaml keeps "no".
    assert mdcms.category_lang_tags(yaml.safe_load(snippet)) == expected
