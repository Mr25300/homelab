#!/usr/bin/env bash
set -euo pipefail

NAME="${1:-}"

if [[ -z "$NAME" ]]; then
    echo "Container name required" >&2
    exit 2
fi

if docker inspect --type=container "$NAME" >/dev/null 2>&1; then
    exit 0
else
    exit 1
fi
