#!/usr/bin/env bash
set -euo pipefail
project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"
# A fresh group context makes the administrator's Docker-group change usable
# without restarting the desktop session. Shell-quote every argument.
if ! id -Gn | tr ' ' '\n' | grep -qx docker && getent group docker | cut -d: -f4 | tr ',' '\n' | grep -qx "$(id -un)"; then
    printf -v tool_command '%q ' "$project_root/scripts/run-tool.sh" "$@"
    exec sg docker -c "exec $tool_command"
fi
source "$project_root/.venv/bin/activate"
export PDK=ihp-sg13cmos5l
export PDK_ROOT="${ASIC_PDK_ROOT:-$HOME/opt/asic-tools/pdk}"
export LIBRELANE_TAG=3.1.0.dev3
export LIBRELANE_IMAGE_OVERRIDE=ghcr.io/librelane/librelane@sha256:d109140b8f17fc54f4fca998beb8124f4949404ec52e339eebd2250854a18b5a
if [[ $# -eq 0 ]]; then
    printf 'Usage: %s COMMAND [ARGUMENT ...]\n' "$0" >&2
    exit 2
fi
exec "$@"
