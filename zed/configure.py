#!/usr/bin/env python3
"""Install the bundled Zed settings with a backup of the previous file."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sys
import tempfile


def read_settings(data):
    """Validate JSON with comments/trailing commas without changing its bytes."""
    string = r'"(?:\\.|[^"\\])*"'
    text = data.decode("utf-8")
    # Match strings first so URLs, globs and escaped quotes stay intact.
    text = re.sub(string + r'|//[^\r\n]*|/\*[\s\S]*?\*/',
                  lambda match: match[0] if match[0].startswith('"') else ' ', text)
    text = re.sub(string + r'|,\s*(?=[}\]])',
                  lambda match: match[0] if match[0].startswith('"') else '', text)
    value = json.loads(text)
    if not isinstance(value, dict) or not value:
        raise ValueError("Expected a non-empty Zed settings object.")
    return value


def prepare(settings, home, check=False, validate_only=False):
    data = settings.read_bytes()
    read_settings(data)
    home = home.resolve()
    destination = home / ".config/zed/settings.json"
    backups = home / ".local/share/macsetup-zed/backups"
    for path in (destination, backups):
        if path.is_symlink() or not path.resolve().is_relative_to(home):
            raise RuntimeError(f"Refusing a symlink or path outside the target home: {path}")
        for parent in path.parents:
            if parent == home:
                break
            if parent.exists() and not parent.is_dir():
                raise RuntimeError(f"Expected a settings directory: {parent}")
    if destination.exists() and not destination.is_file():
        raise RuntimeError(f"Expected a regular settings file: {destination}")
    if backups.exists() and not backups.is_dir():
        raise RuntimeError(f"Expected a backup directory: {backups}")
    if validate_only:
        return
    if check:
        print(f"Would apply Zed {settings.name} at: {destination}")
        print(f"Would back up the existing settings before replacing them under: {backups}")
        return
    if destination.exists() and destination.read_bytes() == data:
        print("The supplied Zed settings are already applied.")
        return

    if destination.exists():
        backups.mkdir(parents=True, exist_ok=True, mode=0o700)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ-")
        backup = Path(tempfile.mkdtemp(prefix=stamp, dir=backups)) / "settings.json"
        with backup.open("xb") as stream:
            os.chmod(backup, 0o600)
            stream.write(destination.read_bytes())
        print(f"Zed settings backup: {backup}")

    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(prefix=".macsetup-zed-", dir=destination.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(data)
        os.replace(temporary, destination)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    print(f"Zed settings applied: {destination}")
    print("Open Zed to use the settings and install the PHP and Material Icon Theme extensions.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("settings", type=Path)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    try:
        prepare(args.settings, Path.home(), check=args.check, validate_only=args.validate_only)
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Zed settings stopped: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
