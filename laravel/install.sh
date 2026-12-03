#!/bin/bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
source "$ROOT/scripts/install-common.sh"
macsetup_init "$@"
macsetup_install_cli 'Laravel CLI' laravel https://laravel.com/install.sh /bin/sh "${LARAVEL_CLI_INSTALL_DIR:-$HOME/.laravel/bin}/laravel"
