#!/usr/bin/env bash
# Fetch Seeed's published reBot arm models (URDF and meshes, about 110 MB).
# They are kept out of git; rerun this script to restore them.
set -euo pipefail
cd "$(dirname "$0")/.."
dest=vendor/reBotArm_control_py
if [ -d "$dest/.git" ]; then
  git -C "$dest" pull --ff-only
else
  mkdir -p vendor
  git clone --depth 1 --filter=blob:none --sparse \
    https://github.com/Seeed-Projects/reBotArm_control_py.git "$dest"
  git -C "$dest" sparse-checkout set urdf config
fi
git -C "$dest" log -1 --format='reBotArm_control_py at %h (%cs)'
