#!/usr/bin/env bash
set -euo pipefail

if (($# < 1)); then
    exit 2
fi

MODE="$1"
shift

case "$MODE" in
    exists|running) ;;
    *) exit 2 ;;
esac

for name in "$@"; do
    case "$MODE" in
        exists)
            if ! docker inspect --type=container -- "$name" >/dev/null 2>&1; then
	        exit 1
	    fi
	    ;;
	running)
	    state=$(docker inspect --type=container --format "{{.State.Running}}" -- "$name" 2>/dev/null || true)
	    if [[ "$state" != "true" ]]; then
	        exit 1
	    fi
	    ;;
    esac
done
