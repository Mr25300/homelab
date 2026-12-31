#!/usr/bin/env bash
set -euo pipefail

LOCK_DIR="/run/bm-locks"

if (($# < 1)); then
    exit 2
fi

MODE="${1:-}"
shift

case "$MODE" in
    lock|unlock) ;;
    *) exit 2 ;;
esac

for name in "$@"; do
    id=$(docker inspect --type=container --format "{{.Id}}" -- "$name" 2>/dev/null || true)

    if [[ -z "$id" ]]; then
        continue
    fi

    lock_file="${LOCK_DIR}/${id}.lock"

    case "$MODE" in
        lock) touch -- "$lock_file" ;;
	unlock) rm -f -- "$lock_file" ;;
    esac
done
