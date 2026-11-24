#!/usr/bin/env bash
# Fetch Seeed's published reBot arm files. They are kept out of git; rerun
# this script to restore them.
#   vendor/reBotArm_control_py   arm models: URDF and meshes, about 130 MB
#   vendor/reBot-DevArm          wrist camera mounts and their notes, a few MB
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p vendor

dest=vendor/reBotArm_control_py
if [ -d "$dest/.git" ]; then
  git -C "$dest" pull --ff-only
else
  git clone --depth 1 --filter=blob:none --sparse \
    https://github.com/Seeed-Projects/reBotArm_control_py.git "$dest"
  git -C "$dest" sparse-checkout set urdf config
fi
git -C "$dest" log -1 --format='reBotArm_control_py at %h (%cs)'

dest=vendor/reBot-DevArm
if [ -d "$dest/.git" ]; then
  git -C "$dest" pull --ff-only
else
  git clone --depth 1 --filter=blob:none --no-checkout \
    https://github.com/Seeed-Projects/reBot-DevArm.git "$dest"
  git -C "$dest" sparse-checkout set --no-cone \
    '/Rebot_Arm_description/Camera/README.md' \
    '/Rebot_Arm_description/Camera/source.json' \
    '/Rebot_Arm_description/Camera/licenses/' \
    '/Rebot_Arm_description/Camera/urdf/' \
    '/Rebot_Arm_description/Camera/meshes/mounts/' \
    '/Rebot_Arm_description/Camera/meshes/uvc32/' \
    '/Rebot_Arm_description/Camera/source/seeed_projects/' \
    '/Rebot_Arm_description/Camera/source/uvc32_description/'
  git -C "$dest" checkout
fi
git -C "$dest" log -1 --format='reBot-DevArm at %h (%cs)'
