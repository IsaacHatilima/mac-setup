#!/bin/bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
source "$ROOT/scripts/install-common.sh"
macsetup_init "$@"
macsetup_install_cli 'Rust (rustup and Cargo)' rustup https://sh.rustup.rs /bin/sh "${CARGO_HOME:-$HOME/.cargo}/bin/rustup" update
