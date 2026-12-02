import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("zed_configure", ROOT / "zed/configure.py")
CONFIGURE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CONFIGURE)


class ZedSettingsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="macsetup-zed-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.home = self.root / "User with spaces"
        self.home.mkdir()
        self.checkout = self.root / "checkout with spaces"
        shutil.copytree(ROOT / "zed", self.checkout / "zed")
        shutil.copytree(ROOT / "scripts", self.checkout / "scripts")
        self.source = self.checkout / "zed/settings.json"
        self.settings = self.home / ".config/zed/settings.json"
        self.backups = self.home / ".local/share/macsetup-zed/backups"
        self.commands = self.root / "commands"
        self.commands.mkdir()
        self.prefix = self.root / "brew prefix"
        (self.prefix / "bin").mkdir(parents=True)
        (self.prefix / "bin/python3").symlink_to(sys.executable)
        self.operations = self.root / "package-operations"
        brew = self.commands / "brew"
        brew.write_text('''#!/bin/bash
set -eu
case "$*" in
  --prefix) printf '%s\\n' "$MACSETUP_TEST_PREFIX" ;;
  'list --formula python') exit 1 ;;
  'install --formula python')
    /bin/ln -s "$MACSETUP_TEST_REAL_PYTHON" "$MACSETUP_TEST_PREFIX/bin/python3"
    printf 'python\\n' >> "$MACSETUP_TEST_OPERATIONS" ;;
  'list --cask zed') [[ ${MACSETUP_TEST_ZED_INSTALLED:-0} == 1 ]] ;;
  'install --cask --force zed'|'upgrade --cask --greedy zed')
    [[ ${MACSETUP_TEST_FAIL_INSTALL:-0} == 0 ]] || exit 23
    printf '%s\\n' "$*" >> "$MACSETUP_TEST_OPERATIONS" ;;
  *) exit 9 ;;
esac
''')
        brew.chmod(0o755)
        self.env = {**os.environ, "HOME": str(self.home), "PATH": f"{self.commands}:/usr/bin:/bin",
                    "MACSETUP_TEST_PREFIX": str(self.prefix), "MACSETUP_TEST_OPERATIONS": str(self.operations),
                    "MACSETUP_TEST_REAL_PYTHON": sys.executable}

    def install(self, *args):
        return subprocess.run(["/bin/bash", str(self.checkout / "zed/install.sh"), *args],
                              env=self.env, capture_output=True, text=True, timeout=10)

    def existing_settings(self, data=b'// original settings\n{"theme": "One Dark",}\n'):
        self.settings.parent.mkdir(parents=True, exist_ok=True)
        self.settings.write_bytes(data)
        return data

    def test_fresh_install_applies_supplied_settings_and_extension_dependencies(self):
        result = self.install()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.operations.read_text(), "install --cask --force zed\n")
        self.assertEqual(self.settings.read_bytes(), self.source.read_bytes())
        self.assertEqual(self.settings.stat().st_mode & 0o777, 0o600)
        self.assertFalse(self.backups.exists())
        values = CONFIGURE.read_settings(self.settings.read_bytes())
        self.assertEqual(values["auto_install_extensions"], {"php": True, "material-icon-theme": True})
        for language in ("TypeScript", "TSX"):
            self.assertEqual(values["languages"][language]["formatter"]["external"], {
                "command": "./node_modules/.bin/vp", "arguments": ["fmt", "--stdin-filepath={buffer_path}"]})
        self.assertEqual(values["languages"]["PHP"]["formatter"]["external"], {
            "command": "./vendor/bin/pint", "arguments": ["-", "--stdin-filename", "{buffer_path}"]})
        self.assertEqual(values["languages"]["PHP"]["language_servers"], ["phptools"])
        self.assertEqual(values["file_scan_exclusions"], ["**/.claude/worktrees", "**/.worktrees", "..."])
        self.assertEqual(values["agent_servers"], {"codex-acp": {"type": "registry"},
                                                  "claude-acp": {"type": "registry"}})

    def test_existing_settings_are_backed_up_exactly_and_other_files_are_preserved(self):
        original = self.existing_settings()
        keymap = self.settings.with_name("keymap.json")
        keymap.write_bytes(b"my key bindings")
        self.env["MACSETUP_TEST_ZED_INSTALLED"] = "1"
        result = self.install()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.operations.read_text(), "upgrade --cask --greedy zed\n")
        backups = list(self.backups.glob("*/settings.json"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_bytes(), original)
        self.assertEqual(backups[0].stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.settings.read_bytes(), self.source.read_bytes())
        self.assertEqual(keymap.read_bytes(), b"my key bindings")

    def test_repeat_run_does_not_rewrite_or_back_up_identical_settings(self):
        self.existing_settings()
        self.assertEqual(self.install().returncode, 0)
        timestamp = self.settings.stat().st_mtime_ns
        backups = list(self.backups.glob("*/settings.json"))
        result = self.install()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.settings.stat().st_mtime_ns, timestamp)
        self.assertEqual(list(self.backups.glob("*/settings.json")), backups)

    def test_preview_makes_no_package_or_settings_changes(self):
        for existing in (False, True):
            with self.subTest(existing=existing):
                original = self.existing_settings() if existing else None
                result = self.install("--check")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("Zed settings.json", result.stdout)
                self.assertFalse(self.operations.exists())
                self.assertFalse(self.backups.exists())
                if existing:
                    self.assertEqual(self.settings.read_bytes(), original)
                else:
                    self.assertEqual(list(self.home.iterdir()), [])

    def test_invalid_settings_stop_before_app_changes(self):
        original = self.existing_settings()
        for invalid in ('{"theme": }', '[]', '{}', '{/* unterminated'):
            with self.subTest(invalid=invalid):
                self.source.write_text(invalid)
                result = self.install()
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(self.operations.exists())
                self.assertFalse(self.backups.exists())
                self.assertEqual(self.settings.read_bytes(), original)

    def test_failed_app_upgrade_preserves_existing_settings(self):
        original = self.existing_settings()
        self.env["MACSETUP_TEST_ZED_INSTALLED"] = "1"
        self.env["MACSETUP_TEST_FAIL_INSTALL"] = "1"
        result = self.install()
        self.assertEqual(result.returncode, 23)
        self.assertEqual(self.settings.read_bytes(), original)
        self.assertFalse(self.backups.exists())

    def test_missing_python_is_installed_before_zed_and_settings(self):
        (self.prefix / "bin/python3").unlink()
        result = self.install()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.operations.read_text(), "python\ninstall --cask --force zed\n")
        self.assertEqual(self.settings.read_bytes(), self.source.read_bytes())

    def test_missing_python_preview_does_not_write_or_install(self):
        (self.prefix / "bin/python3").unlink()
        result = self.install("--check")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Zed settings.json", result.stdout)
        self.assertIn("Python", result.stdout)
        self.assertFalse(self.operations.exists())
        self.assertEqual(list(self.home.iterdir()), [])

    def test_symlink_settings_are_left_unchanged(self):
        target = self.home / "managed-settings.json"
        target.write_bytes(b"preserve this file")
        self.settings.parent.mkdir(parents=True)
        self.settings.symlink_to(target)
        result = self.install()
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.operations.exists())
        self.assertTrue(self.settings.is_symlink())
        self.assertEqual(target.read_bytes(), b"preserve this file")

    def test_settings_directory_outside_home_is_rejected(self):
        outside = self.root / "outside"
        outside.mkdir()
        (self.home / ".config").symlink_to(outside, target_is_directory=True)
        result = self.install()
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.operations.exists())
        self.assertEqual(list(outside.iterdir()), [])

    def test_failed_atomic_write_leaves_original_and_backup(self):
        original = self.existing_settings()
        with mock.patch.object(CONFIGURE.os, "replace", side_effect=OSError("test write failure")):
            with self.assertRaises(OSError):
                CONFIGURE.prepare(self.source, self.home)
        self.assertEqual(self.settings.read_bytes(), original)
        self.assertEqual(next(self.backups.glob("*/settings.json")).read_bytes(), original)
        self.assertEqual(list(self.settings.parent.glob(".macsetup-zed-*")), [])

    def test_jsonc_validation_preserves_urls_globs_and_string_punctuation(self):
        data = br'''// header
        {
            "url": "https://example.test/a//b",
            "glob": "**/.worktrees/**", /* comment */
            "text": "escaped \"quote\", } and , ]",
            "items": ["value",],
        }
        '''
        self.assertEqual(CONFIGURE.read_settings(data), {
            "url": "https://example.test/a//b", "glob": "**/.worktrees/**",
            "text": 'escaped "quote", } and , ]', "items": ["value"]})


if __name__ == "__main__":
    unittest.main()
