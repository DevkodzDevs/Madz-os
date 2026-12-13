#!/bin/bash
# Build the Madz OS ISO on a Debian/Ubuntu machine (needs root, ~20 GB disk, 30-60 min).
# Easiest path: push to GitHub and let Actions build it (see README).
set -euo pipefail
cd "$(dirname "$0")"
[ "$(id -u)" -eq 0 ] || exec sudo "$0" "$@"
if ! command -v lb >/dev/null; then
  apt-get update && apt-get install -y live-build debootstrap xorriso squashfs-tools mtools dosfstools
fi
lb clean --purge || true
lb config
lb build
ls -lh ./*.iso
echo "Done. Write it to USB with: sudo dd if=$(ls ./*.iso | head -1) of=/dev/sdX bs=4M status=progress oflag=sync"
