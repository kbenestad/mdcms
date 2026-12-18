"""Shared fixtures for the MD-CMS test suite.

Every test runs offline and with a throwaway home directory, so the suite never
touches the real registry (~/.config/mdcms) or the network.
"""
import shutil
import sys
import urllib.error
import urllib.request
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

import mdcms  # noqa: E402


@pytest.fixture(autouse=True)
def offline_and_isolated(monkeypatch, tmp_path):
    def no_network(*args, **kwargs):
        raise urllib.error.URLError("network disabled in tests")

    monkeypatch.setattr(urllib.request, "urlopen", no_network)
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("MDCMS_NO_COMPLETION", "1")
    monkeypatch.setattr(mdcms, "REGISTRY_FILE", tmp_path / "home" / ".config" / "mdcms" / "sites.json")


@pytest.fixture
def site(tmp_path):
    """A fresh copy of the starter template in app/."""
    dest = tmp_path / "site"
    shutil.copytree(REPO / "app", dest)
    return dest
