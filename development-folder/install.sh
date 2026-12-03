#!/bin/bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
source "$ROOT/scripts/install-common.sh"
macsetup_init "$@"

folder="${HOME:?HOME must be set}/Development"
if (( MACSETUP_CHECK )); then
  printf 'Would ensure the folder exists: %s\n' "$folder"
else
  mkdir -p -- "$folder"
  printf 'Development folder ready: %s\n' "$folder"
fi
