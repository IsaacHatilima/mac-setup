import errno
import fcntl
import os
from pathlib import Path
import pty
import select
import shutil
import signal
import struct
import subprocess
import tempfile
import termios
import time
import unittest


ROOT = Path(__file__).resolve().parents[1]
COMPONENTS = [
    "terminal/setup.sh", "development-folder/install.sh", "raycast/install.sh", "rectangle/install.sh",
    "bruno/install.sh", "codex/install.sh",
    "claude/install.sh", "claude-app/install.sh", "t3codes/install.sh",
    "datagrip/install.sh", "caskhub/install.sh", "vorssaint/install.sh", "obsidian/install.sh",
    "brave/install.sh", "spotify/install.sh", "rust/install.sh", "laravel/install.sh",
    "zed/install.sh", "gh/install.sh", "ripgrep/install.sh", "fd/install.sh",
    "jq/install.sh", "orbstack/install.sh", "shottr/install.sh", "localsend/install.sh",
    "stats/install.sh",
]
# Kept in the checkout for running on its own, but not part of the full install.
STANDALONE = ["leard/install.sh"]


class RootInstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="macsetup-root-install-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "checkout with spaces"
        self.root.mkdir()
        if (ROOT / "install.sh").exists():
            shutil.copy2(ROOT / "install.sh", self.root / "install.sh")
        shutil.copy2(ROOT / "install", self.root / "install")
        (self.root / "scripts").mkdir()
        shutil.copy2(ROOT / "scripts/select-components.sh", self.root / "scripts/select-components.sh")
        self.log = self.root / "component-calls"
        self.commands = self.root / "commands"
        self.commands.mkdir()
        self.home = self.root / "home with spaces"
        self.home.mkdir()
        self.prefix = self.root / "brew prefix"
        (self.prefix / "bin").mkdir(parents=True)
        self.python = self.prefix / "bin/python3"
        self.python_receipt = self.root / "python-receipt"
        self.python_receipt.write_text("Existing Python package.\n")
        self.python_ready = self.root / "python-ready"
        self.python_template = self.root / "python-template"
        self.python_template.write_text('''#!/bin/bash
set -eu
[[ "$1" == -I && "$2" == -S && "$3" == -c ]] || exit 8
: > "$MACSETUP_TEST_PYTHON_READY"
''')
        self.python_template.chmod(0o755)
        shutil.copy2(self.python_template, self.python)
        brew = self.commands / "brew"
        brew.write_text('''#!/bin/bash
set -eu
case "$*" in
  --prefix) printf '%s\\n' "$MACSETUP_TEST_PREFIX" ;;
  'list --formula python') [[ -f "$MACSETUP_TEST_PYTHON_RECEIPT" ]] ;;
  'install python'|'reinstall python'|'upgrade python')
    [[ ${MACSETUP_TEST_PYTHON_INSTALL_FAIL:-0} == 0 ]] || exit 23
    if [[ "$1" == install && -f "$MACSETUP_TEST_PYTHON_RECEIPT" ]]; then exit 0; fi
    if [[ ${MACSETUP_TEST_INSTALL_BROKEN_PYTHON:-0} == 1 ]]; then
      printf '#!/bin/bash\\nexit 1\\n' > "$MACSETUP_TEST_PREFIX/bin/python3"
      /bin/chmod +x "$MACSETUP_TEST_PREFIX/bin/python3"
    else
      /bin/cp "$MACSETUP_TEST_PYTHON_TEMPLATE" "$MACSETUP_TEST_PREFIX/bin/python3"
    fi
    printf 'Installed Python.\\n' > "$MACSETUP_TEST_PYTHON_RECEIPT"
    ;;
  *) exit 7 ;;
esac
''')
        brew.chmod(0o755)
        for name in COMPONENTS + STANDALONE:
            path = self.root / name
            path.parent.mkdir()
            path.write_text('''#!/bin/bash
set -eu
[[ -f "$MACSETUP_TEST_PYTHON_READY" ]] || exit 32
[[ "$(command -v python3)" == "$MACSETUP_TEST_PREFIX/bin/python3" ]] || exit 33
printf '%s\\n' "$0" "$#" "$@" >> "$MACSETUP_TEST_CALLS"
[[ "$0" != *"${MACSETUP_TEST_FAIL_COMPONENT:-no-failure}" ]] || exit 29
''')
            path.chmod(0o755)
        self.env = {**os.environ, "MACSETUP_TEST_CALLS": str(self.log),
                    "HOME": str(self.home),
                    "PATH": f"{self.commands}:/usr/bin:/bin",
                    "MACSETUP_TEST_PREFIX": str(self.prefix),
                    "MACSETUP_TEST_PYTHON_READY": str(self.python_ready),
                    "MACSETUP_TEST_PYTHON_TEMPLATE": str(self.python_template),
                    "MACSETUP_TEST_PYTHON_RECEIPT": str(self.python_receipt)}

    def run_installer(self, *args):
        return subprocess.run(["/bin/bash", str(self.root / "install.sh"), *args],
                              cwd=self.root.parent, env=self.env, capture_output=True,
                              text=True, timeout=10)

    def run_menu(self, keys, *args, rows=24):
        master, slave = pty.openpty()
        original_settings = termios.tcgetattr(slave)
        fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", rows, 80, 0, 0))
        command = [str(self.root / "install"), *args]
        process = subprocess.Popen(command, cwd=self.root.parent,
                                   env={**self.env, "TERM": "xterm-256color"},
                                   stdin=slave, stdout=slave, stderr=slave)
        output = bytearray()
        sent = False
        deadline = time.monotonic() + 10
        try:
            while True:
                ready, _, _ = select.select([master], [], [], 0.05)
                if ready:
                    try:
                        chunk = os.read(master, 65536)
                    except OSError as error:
                        if error.errno != errno.EIO:
                            raise
                        chunk = b""
                    output.extend(chunk)
                if not sent and b"All tools selected." in output:
                    if isinstance(keys, int):
                        process.send_signal(keys)
                    else:
                        os.write(master, keys)
                    sent = True
                if process.poll() is not None and not ready:
                    break
                if time.monotonic() > deadline:
                    self.fail(f"Checklist did not finish: {output.decode(errors='replace')}")
            self.assertTrue(sent, output.decode(errors="replace"))
            restored_settings = termios.tcgetattr(slave)
            # macOS sets the transient PENDIN bit even after a plain stty
            # save/restore; compare all configured modes and control characters.
            for settings in (original_settings, restored_settings):
                settings[3] &= ~termios.PENDIN
            self.assertEqual(restored_settings, original_settings)
            self.assertIn(b"\033[?25h", output)
            self.assertIn(b"\033[?1049l", output)
            return subprocess.CompletedProcess(command, process.returncode,
                                               output.decode(errors="replace"), "")
        finally:
            if process.poll() is None:
                process.kill()
            process.wait(timeout=5)
            os.close(master)
            os.close(slave)

    def calls(self):
        lines = self.log.read_text().splitlines() if self.log.exists() else []
        calls = []
        while lines:
            path = str(Path(lines.pop(0)).relative_to(self.root))
            count = int(lines.pop(0))
            args = lines[:count]
            del lines[:count]
            calls.append((path, args))
        return calls

    def test_default_runs_every_component_in_dependency_order(self):
        result = self.run_installer()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls(), [(name, []) for name in COMPONENTS])

    def test_checklist_enter_defaults_to_all_tools(self):
        result = self.run_menu(b"\n")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("[x] All tools (default)", result.stdout)
        self.assertEqual(self.calls(), [(name, []) for name in COMPONENTS])

    def test_checklist_scrolls_and_installs_only_selected_tools_in_order(self):
        result = self.run_menu(b"\033[A \033[A \n", rows=12)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("> [x] Stats", result.stdout)
        self.assertIn("> [x] LocalSend", result.stdout)
        self.assertEqual(self.calls(), [("localsend/install.sh", []), ("stats/install.sh", [])])

    def test_checklist_aliases_apply_only_to_selected_terminal(self):
        keys = b"\033[B " + b"\033[B" * COMPONENTS.index("gh/install.sh") + b" \n"
        result = self.run_menu(keys, "--alias")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.calls(), [("terminal/setup.sh", ["--alias"]), ("gh/install.sh", [])])

    def test_checklist_claude_desktop_can_be_selected_without_its_cli(self):
        claude_app = COMPONENTS.index("claude-app/install.sh")
        keys = b"\033[B" * (claude_app + 1) + b" \n"
        result = self.run_menu(keys)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.calls(), [("claude-app/install.sh", [])])
        self.assertIn("Claude desktop app (includes Claude Code)", result.stdout)

    def use_real_folder_component(self):
        shutil.copy2(ROOT / "development-folder/install.sh", self.root / "development-folder/install.sh")
        shutil.copy2(ROOT / "scripts/install-common.sh", self.root / "scripts/install-common.sh")
        # A folder-only selection must not touch Homebrew or require Python.
        (self.commands / "brew").write_text("#!/bin/sh\nexit 99\n")
        self.python.unlink()

    def test_checklist_folder_only_uses_current_home_without_packages(self):
        self.use_real_folder_component()
        keys = b"\033[B" * (COMPONENTS.index("development-folder/install.sh") + 1) + b" \n"
        result = self.run_menu(keys, "--alias")
        self.assertEqual(result.returncode, 0, result.stdout)
        folder = self.home / "Development"
        self.assertTrue(folder.is_dir())
        self.assertIn(str(folder), result.stdout)
        self.assertEqual(self.calls(), [])
        self.assertFalse(self.python_ready.exists())
        self.assertFalse((self.home / "Developer").exists())
        project = folder / "existing-project.txt"
        project.write_text("Keep this project.\n")
        result = self.run_menu(keys)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(project.read_text(), "Keep this project.\n")
        self.assertFalse(self.python_ready.exists())

    def test_checklist_folder_only_preview_creates_nothing(self):
        self.use_real_folder_component()
        keys = b"\033[B" * (COMPONENTS.index("development-folder/install.sh") + 1) + b" \n"
        result = self.run_menu(keys, "--check")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("development-folder/install.sh", result.stdout)
        self.assertNotIn("Would ensure Homebrew", result.stdout)
        self.assertFalse((self.home / "Development").exists())
        self.assertEqual(self.calls(), [])
        self.assertFalse(self.python_ready.exists())

    def test_checklist_preview_does_not_prepare_python_or_run_components(self):
        result = self.run_menu(b"\033[B \n", "--check", "--alias")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("terminal/setup.sh --alias", result.stdout)
        self.assertNotIn("raycast/install.sh", result.stdout)
        self.assertEqual(self.calls(), [])
        self.assertFalse(self.python_ready.exists())
        self.assertEqual(self.python_receipt.read_text(), "Existing Python package.\n")

    def test_checklist_selecting_all_clears_individual_choices(self):
        result = self.run_menu(b"\033[B \033[A \n")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.calls(), [(name, []) for name in COMPONENTS])
        last_frame = result.stdout.split("\033[H\033[2J")[-1].split("Selected tools:")[0]
        self.assertIn("[x] All tools (default)", last_frame)
        self.assertIn("[ ] Terminal setup", last_frame)

    def test_checklist_empty_selection_cannot_start_installation(self):
        result = self.run_menu(b" \nq")
        self.assertEqual(result.returncode, 130, result.stdout)
        self.assertIn("Select at least one tool.", result.stdout)
        self.assertEqual(self.calls(), [])
        self.assertFalse(self.python_ready.exists())

    def test_checklist_can_deselect_an_individual_tool(self):
        result = self.run_menu(b"\033[B  \nq")
        self.assertEqual(result.returncode, 130, result.stdout)
        self.assertIn("Select at least one tool.", result.stdout)
        self.assertEqual(self.calls(), [])
        self.assertFalse(self.python_ready.exists())

    def test_checklist_cancellation_restores_terminal_without_installs(self):
        for keys in (b"q", b"\033", signal.SIGINT):
            with self.subTest(keys=keys):
                result = self.run_menu(keys)
                self.assertEqual(result.returncode, 130, result.stdout)
                self.assertEqual(self.calls(), [])
                self.assertFalse(self.python_ready.exists())

    def test_checklist_does_not_require_unselected_installers(self):
        (self.root / "spotify/install.sh").unlink()
        result = self.run_menu(b"\033[B \n")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.calls(), [("terminal/setup.sh", [])])

    def test_checklist_rejects_noninteractive_input_before_changes(self):
        result = subprocess.run([str(self.root / "install")], env=self.env,
                                input="\n", capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("interactive terminal", result.stderr)
        self.assertEqual(self.calls(), [])
        self.assertFalse(self.python_ready.exists())

    def test_all_option_bypasses_checklist_without_a_terminal(self):
        result = subprocess.run([str(self.root / "install"), "--all", "--check"],
                                env=self.env, capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        for component in COMPONENTS:
            self.assertIn(component, result.stdout)
        self.assertNotIn("choose tools", result.stdout)
        self.assertEqual(self.calls(), [])
        self.assertFalse(self.python_ready.exists())

    def test_alias_option_is_forwarded_only_to_terminal(self):
        result = self.run_installer("--alias")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls(), [(COMPONENTS[0], ["--alias"]),
                                       *[(name, []) for name in COMPONENTS[1:]]])

    def test_preview_does_not_execute_any_component(self):
        for args in (("--check",), ("--check", "--alias")):
            with self.subTest(args=args):
                result = self.run_installer(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertFalse(self.log.exists())
                self.assertFalse(self.python_ready.exists())
                self.assertIn("Python", result.stdout)
                for name in COMPONENTS:
                    self.assertIn(name, result.stdout)
                if "--alias" in args:
                    self.assertIn("--alias", result.stdout)

    def test_component_failure_stops_later_installs(self):
        self.env["MACSETUP_TEST_FAIL_COMPONENT"] = "bruno/install.sh"
        result = self.run_installer()
        self.assertEqual(result.returncode, 29)
        self.assertEqual([name for name, _ in self.calls()],
                         COMPONENTS[:COMPONENTS.index("bruno/install.sh") + 1])
        self.assertIn("bruno/install.sh", result.stderr)

    def test_lerd_is_not_installed_or_previewed(self):
        for args in ((), ("--check",)):
            with self.subTest(args=args):
                result = self.run_installer(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertNotIn("leard/install.sh", [name for name, _ in self.calls()])
                self.assertNotIn("leard", result.stdout)
                self.assertNotIn("Lerd", result.stdout)

    def test_missing_lerd_installer_does_not_stop_installation(self):
        (self.root / "leard/install.sh").unlink()
        result = self.run_installer()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([name for name, _ in self.calls()], COMPONENTS)

    def test_help_does_not_mention_lerd(self):
        result = self.run_installer("--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("Lerd", result.stdout)

    def test_missing_python_is_installed_before_any_component(self):
        self.python.unlink()
        self.python_receipt.unlink()
        result = self.run_installer()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.python_receipt.exists())
        self.assertTrue(self.python_ready.exists())
        self.assertEqual([name for name, _ in self.calls()], COMPONENTS)

    def test_working_python_is_upgraded_before_components(self):
        result = self.run_installer()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.python_receipt.read_text(), "Installed Python.\n")
        self.assertTrue(self.python_ready.exists())

    def test_python_upgrade_failure_stops_all_components(self):
        self.env["MACSETUP_TEST_PYTHON_INSTALL_FAIL"] = "1"
        result = self.run_installer()
        self.assertEqual(result.returncode, 23)
        self.assertFalse(self.log.exists())

    def test_broken_installed_python_is_repaired(self):
        self.python.write_text("#!/bin/bash\nexit 1\n")
        result = self.run_installer()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.python_receipt.read_text(), "Installed Python.\n")
        self.assertTrue(self.python_ready.exists())
        self.assertEqual([name for name, _ in self.calls()], COMPONENTS)

    def test_python_install_failure_stops_all_components(self):
        self.python.unlink()
        self.python_receipt.unlink()
        self.env["MACSETUP_TEST_PYTHON_INSTALL_FAIL"] = "1"
        result = self.run_installer()
        self.assertEqual(result.returncode, 23)
        self.assertFalse(self.log.exists())
        self.assertFalse(self.python_ready.exists())

    def test_nonfunctional_python_after_install_stops_all_components(self):
        self.python.unlink()
        self.python_receipt.unlink()
        self.env["MACSETUP_TEST_INSTALL_BROKEN_PYTHON"] = "1"
        result = self.run_installer()
        self.assertEqual(result.returncode, 1)
        self.assertIn("Python", result.stderr)
        self.assertFalse(self.log.exists())

    def test_missing_component_stops_before_installation(self):
        (self.root / "spotify/install.sh").unlink()
        result = self.run_installer()
        self.assertEqual(result.returncode, 1)
        self.assertIn("spotify/install.sh", result.stderr)
        self.assertFalse(self.log.exists())

    def test_unknown_option_does_not_start_installation(self):
        result = self.run_installer("--unknown")
        self.assertEqual(result.returncode, 2)
        self.assertFalse(self.log.exists())

    def test_help_does_not_start_installation(self):
        result = self.run_installer("--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--alias", result.stdout)
        self.assertIn("--check", result.stdout)
        self.assertFalse(self.log.exists())


if __name__ == "__main__":
    unittest.main()
