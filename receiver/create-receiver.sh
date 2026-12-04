#!/usr/bin/env bash
# Create the example receiver in a folder of your choice.
set -euo pipefail

target="${1:-$HOME/nexus-receiver}"
mkdir -p "$target"
cp "$(dirname "$0")/nexus_receiver.py" "$target/"

# Shared secret used to sign announcements. An existing one is kept.
if [ ! -s "$target/secret" ]; then
    (umask 077 && openssl rand -hex 32 > "$target/secret")
fi

echo "Receiver created in $target"
echo "Start it with: python3 \"$target/nexus_receiver.py\""
