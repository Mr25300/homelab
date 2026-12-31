#!/usr/bin/env bash
set -euo pipefail

if (($# < 1)); then
    exit 2
fi

MOD_TYPE="${1:-}"
shift

case "$MOD_TYPE" in
    start|stop) ;;
    *) exit 2 ;;
esac

for name in "$@"; do
    if docker inspect --type=container -- "$name" >/dev/null 2>&1; then
	docker "$MOD_TYPE" -- "$name" || true
    fi
done
