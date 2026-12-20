"""Version parsing and site-version detection."""
import pytest

import mdcms


@pytest.mark.parametrize("raw, expected", [
    ("0.14.1", (0, 14, 1)),
    ("v0.6.6", (0, 6, 6)),
    ("0.6.6-beta.1", (0, 6, 6)),
    ("0.4", (0, 4)),
])
def test_parse_ver(raw, expected):
    assert mdcms._parse_ver(raw) == expected


def test_parse_ver_orders_numerically_not_as_text():
    assert mdcms._parse_ver("0.10.0") > mdcms._parse_ver("0.9.9")


def test_version_status(monkeypatch):
    monkeypatch.setattr(mdcms, "CLI_VERSION", "0.14.1")
    monkeypatch.setattr(mdcms, "MIN_SUPPORTED_VERSION", "0.3")
    assert mdcms.version_status("0.14.1")[0] == "ok"
    assert mdcms.version_status("0.14.0")[0] == "outdated"
    assert mdcms.version_status("0.15.0")[0] == "newer"
    assert mdcms.version_status("0.2")[0] == "unsupported"


def write_config(tmp_path, text):
    (tmp_path / "config.yml").write_text(text, encoding="utf-8")
    return tmp_path


def test_read_site_version_banner(tmp_path):
    write_config(tmp_path, "# MD-CMS\n# CURRENT VERSION: 0.14.1 - 18 December 2026\nsitename: x\n")
    assert mdcms.read_site_version(tmp_path) == "0.14.1"


def test_read_site_version_legacy_marker(tmp_path):
    write_config(tmp_path, "# mdcms v0.5 | DO NOT REMOVE THIS COMMENT\nsitename: x\n")
    assert mdcms.read_site_version(tmp_path) == "0.5"


def test_read_site_version_ignores_body_below_header(tmp_path):
    body = "sitename: x\n" * 30 + "# CURRENT VERSION: 9.9.9 - nowhere\n"
    write_config(tmp_path, body)
    assert mdcms.read_site_version(tmp_path) is None


def test_read_site_version_missing_config(tmp_path):
    assert mdcms.read_site_version(tmp_path) is None


def test_starter_template_has_a_readable_version():
    from conftest import REPO
    assert mdcms.read_site_version(REPO / "app") is not None


@pytest.mark.parametrize("text, expected", [
    ("# mdcms theme v0.6.0\npalette: {}\n", "0.6.0"),
    ("# mdcms v0.4 | DO NOT REMOVE THIS COMMENT\n", "0.4"),
    ("palette: {}\n", None),
])
def test_theme_version_from_text(text, expected):
    assert mdcms.theme_version_from_text(text) == expected


@pytest.mark.parametrize("value, expected", [
    (True, True), (False, False), ("yes", True), ("Yes ", True), ("on", True),
    ("1", True), ("no", False), ("", False), (None, False),
])
def test_is_yes(value, expected):
    assert mdcms.is_yes(value) is expected
