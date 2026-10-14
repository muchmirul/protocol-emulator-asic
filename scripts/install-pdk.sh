#!/usr/bin/env bash
set -euo pipefail
pdk_root="${ASIC_PDK_ROOT:-$HOME/opt/asic-tools/pdk}"
pdk_revision=2bbec755dc67ca3db0261c3d6163e15735d66710
mkdir -p "$pdk_root"
if [[ ! -d "$pdk_root/.git" ]] && [[ -n "$(ls -A "$pdk_root")" ]]; then
    printf 'Refusing to initialize a nonempty PDK directory: %s\n' "$pdk_root" >&2
    exit 1
fi
git -C "$pdk_root" init -q
if [[ "$(git -C "$pdk_root" rev-parse HEAD 2>/dev/null || true)" != "$pdk_revision" ]]; then
    git -C "$pdk_root" config remote.origin.url https://github.com/IHP-GmbH/IHP-Open-PDK.git
    git -C "$pdk_root" config remote.origin.promisor true
    git -C "$pdk_root" config remote.origin.partialclonefilter blob:none
    git -C "$pdk_root" fetch --filter=blob:none --depth 1 origin "$pdk_revision"
    git -C "$pdk_root" checkout --detach "$pdk_revision"
fi
# CMOS5L links shared extraction and device files from the sibling PDK directory.
git -C "$pdk_root" sparse-checkout set ihp-sg13cmos5l ihp-sg13g2
test -f "$pdk_root/ihp-sg13cmos5l/libs.tech/librelane/config.tcl"
test -f "$pdk_root/ihp-sg13cmos5l/libs.tech/librelane/IHP_rcx_patterns.rules"
printf 'IHP-Open-PDK %s\n' "$pdk_revision" > "$pdk_root/ihp-sg13cmos5l/SOURCES"
printf 'CMOS5L PDK ready: %s (%s)\n' "$pdk_root" "$pdk_revision"
