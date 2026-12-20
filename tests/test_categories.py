"""Category variants and date categories."""
import pytest

import mdcms


@pytest.mark.parametrize("code, expected", [
    ("20260704", True),
    ("20240229", True),   # leap day
    ("20230229", False),  # not a leap year
    ("20261345", False),
    ("2026074", False),
    ("en", False),
    (None, False),
])
def test_is_date_category_code(code, expected):
    assert mdcms.is_date_category_code(code) is expected


def test_format_date_category():
    assert mdcms.format_date_category("20260704") == "4 July 2026"


@pytest.mark.parametrize("rel, codes, dates, expected", [
    ("pages/about.md", {"nb"}, False, ("pages/about", None)),
    ("pages/about.nb.md", {"nb"}, False, ("pages/about", "nb")),
    ("pages/about.de.md", {"nb"}, False, ("pages/about.de", None)),  # undeclared code
    ("pages/report.20260704.md", set(), True, ("pages/report", "20260704")),
    ("pages/report.20260704.md", set(), False, ("pages/report.20260704", None)),
    ("pages/report.20261345.md", set(), True, ("pages/report.20261345", None)),
    ("pages/v1.2/intro.md", {"2"}, False, ("pages/v1.2/intro", None)),  # dot in folder name
    ("pages/image.png", set(), False, (None, None)),
])
def test_identify_variant(rel, codes, dates, expected):
    assert mdcms.identify_variant(rel, codes, dates) == expected


def test_select_primary_prefers_default_code():
    variants = {None: {"file": "a.md"}, "nb": {"file": "a.nb.md"}}
    assert mdcms.select_primary(variants, "nb")["file"] == "a.nb.md"
    assert mdcms.select_primary(variants, "en")["file"] == "a.md"
