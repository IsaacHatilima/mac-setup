#!/bin/bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
source "$ROOT/scripts/install-common.sh"
macsetup_init "$@"
settings="$ROOT/zed/settings.json"
[[ -f "$settings" ]] || { echo "Missing Zed settings: $settings" >&2; exit 1; }
macsetup_require_brew
prefix="$("$MACSETUP_BREW_BIN" --prefix)"
python_bin="$prefix/bin/python3"
if [[ ! -x "$python_bin" ]]; then
  macsetup_install_formula python Python
  if (( MACSETUP_CHECK )); then
    macsetup_install_cask zed 'Zed'
    echo "Would validate and apply Zed settings.json with an existing-settings backup after Python is available."
    exit 0
  fi
fi
# Validate the supplied settings and destination before changing the application.
"$python_bin" "$ROOT/zed/configure.py" "$settings" --validate-only
macsetup_install_cask zed 'Zed'
args=("$ROOT/zed/configure.py" "$settings")
(( MACSETUP_CHECK )) && args+=(--check)
"$python_bin" "${args[@]}"
