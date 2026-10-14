#!/usr/bin/env bash
set -uo pipefail
date --iso-8601=seconds
uname -srm
grep -E '^(PRETTY_NAME|VERSION_ID)=' /etc/os-release
lscpu | sed -n '1,20p'
nproc
free -h
df -h .
git --version
python3 --version
printf 'System Python: '
/usr/bin/python3 --version
docker --version
docker info --format 'Docker server={{.ServerVersion}}; architecture={{.Architecture}}; CPUs={{.NCPU}}; memory_bytes={{.MemTotal}}'
iverilog -V 2>&1 | head -n 1
python -m librelane --version
id
getent group docker
printf '\nTemplate revision: '
git rev-parse template/cmos5l
printf 'Support-tools revision: '
git -C tt rev-parse HEAD
printf 'PDK revision: '
git -C "${PDK_ROOT:?}" rev-parse HEAD
cat "$PDK_ROOT/ihp-sg13cmos5l/SOURCES"
