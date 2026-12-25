#!/usr/bin/env bash
set -euo pipefail

pkill -x waybar 2>/dev/null || true
while pgrep -u "$UID" -x waybar >/dev/null 2>&1; do
    sleep 0.2
done

nohup waybar >/dev/null 2>&1 &
disown
