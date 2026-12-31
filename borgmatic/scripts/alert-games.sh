#!/usr/bin/env bash
set -euo pipefail

if (($# < 2)); then
    exit 2
fi

GAME_TYPE="${1:-}"
MESSAGE="${2:-}"
shift 2

case "$GAME_TYPE" in
    minecraft|terraria) ;;
    *) exit 2 ;;
esac

for name in "$@"; do
    running=$(docker inspect --type=container --format "{{.State.Running}}" -- "$name" 2>/dev/null || true)

    if [[ "$running" = "true" ]]; then
	if [[ "$GAME_TYPE" = "minecraft" ]]; then
	    payload=$(printf '{"text":"[%s] %s","color":"gold"}' "Server" "$MESSAGE")
	    docker exec -- "$name" rcon-cli "tellraw @a ${payload}" || true
	elif [[ "$GAME_TYPE" = "terraria" ]]; then
            docker exec -- "$name" inject "say ${MESSAGE}" || true
        fi
    fi
done
