"""`mdcms upgrade` safety checks. Nothing here downloads or installs anything."""
import sys

import click
import pytest
from click.testing import CliRunner

import mdcms


def print_cmd(text):
    return [sys.executable, "-c", f"print({text!r})"]


def test_download_with_wrong_version_is_rejected_and_deleted(tmp_path):
    # Regression (v0.13.2): latest/ can still hold the previous build while
    # mdcms.py on main already announces the new version.
    download = tmp_path / "mdcms.new"
    download.write_bytes(b"binary")
    with pytest.raises(click.ClickException, match="v0.14.0, not v0.14.1"):
        mdcms._check_download_version(print_cmd("mdcms v0.14.0"), "0.14.1", download)
    assert not download.exists()


def test_download_with_right_version_is_accepted(tmp_path):
    download = tmp_path / "mdcms.new"
    download.write_bytes(b"binary")
    mdcms._check_download_version(print_cmd("mdcms v0.14.1"), "0.14.1", download)
    assert download.exists()


def test_unreadable_version_warns_but_continues(tmp_path, capsys):
    download = tmp_path / "mdcms.new"
    download.write_bytes(b"binary")
    mdcms._check_download_version(print_cmd(""), "0.14.1", download)
    assert download.exists()
    assert "could not read the version" in capsys.readouterr().out


def test_upgrade_does_nothing_when_already_current(monkeypatch):
    monkeypatch.setattr(mdcms, "_fetch_latest_version", lambda: mdcms.CLI_VERSION)

    def must_not_run(*args, **kwargs):
        raise AssertionError("upgrade tried to install")

    for name in ("_upgrade_package", "_upgrade_dpkg", "_upgrade_binary"):
        monkeypatch.setattr(mdcms, name, must_not_run)
    result = CliRunner().invoke(mdcms.cli, ["upgrade"])
    assert result.exit_code == 0, result.output
    assert "Already up to date" in result.output


def test_upgrade_offline_fails_cleanly():
    result = CliRunner().invoke(mdcms.cli, ["upgrade"])
    assert result.exit_code == 1
    assert "Could not check for updates" in result.output
    assert "Traceback" not in result.output


def test_version_flag_works_offline():
    result = CliRunner().invoke(mdcms.cli, ["--version"])
    assert result.exit_code == 0
    assert f"mdcms v{mdcms.CLI_VERSION}" in result.output
