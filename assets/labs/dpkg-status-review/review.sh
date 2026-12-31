#!/bin/sh
# Closed fixture only; never query the host package database.
set -eu
base=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
lab=$(mktemp -d)
trap 'rm -rf -- "$lab"' EXIT
cp -- "$base/status-fixture.txt" "$lab/status"
export LC_ALL=C
dpkg-query --admindir="$lab" --no-pager -W -f='${binary:Package}|${Architecture}|${Version}|${db:Status-Want}|${db:Status-Eflag}|${db:Status-Status}\n' > "$lab/rows"
sort "$lab/rows"
