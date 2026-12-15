#!/usr/bin/env bash
# Fetch Seeed's published reBot arm files and Orbbec's Gemini 305 model. They
# are kept out of git; rerun this script to restore them.
#   vendor/reBotArm_control_py   arm models: URDF and meshes, about 130 MB
#   vendor/reBot-DevArm          wrist camera mount, base plate and their licences, a few MB
#   vendor/OrbbecSDK_ROS2        Gemini 305 URDF and meshes, a few MB
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p vendor

pinned=false
case "${1:-}" in
  --pinned) pinned=true ;;
  '') ;;
  *) echo 'usage: tools/fetch_vendor.sh [--pinned]' >&2; exit 2 ;;
esac

select_revision() {
  local directory=$1 revision=$2
  if "$pinned"; then
    git -C "$directory" fetch --depth 1 origin "$revision"
    git -C "$directory" checkout --detach FETCH_HEAD
  elif git -C "$directory" symbolic-ref -q HEAD >/dev/null; then
    git -C "$directory" pull --ff-only
  else
    # A previous pinned build can be refreshed without changing local branches.
    git -C "$directory" fetch --depth 1 origin HEAD
    git -C "$directory" checkout --detach FETCH_HEAD
  fi
}

dest=vendor/reBotArm_control_py
if [ ! -d "$dest/.git" ]; then
  git clone --depth 1 --filter=blob:none --sparse \
    https://github.com/Seeed-Projects/reBotArm_control_py.git "$dest"
  git -C "$dest" sparse-checkout set urdf config
fi
select_revision "$dest" 131dcf2c252802be54903e3f14c3222e16ce4125
git -C "$dest" log -1 --format='reBotArm_control_py at %h (%cs)'

dest=vendor/reBot-DevArm
if [ ! -d "$dest/.git" ]; then
  git clone --depth 1 --filter=blob:none --no-checkout \
    https://github.com/Seeed-Projects/reBot-DevArm.git "$dest"
  git -C "$dest" sparse-checkout init --no-cone
fi
select_revision "$dest" 9b530bbfd3150d4383e1dadb7fce864c2f64c638
# Read patterns from stdin so Git Bash does not turn /Rebot_Arm_description
# into an absolute Windows path. Reapplying these also repairs older checkouts.
git -C "$dest" sparse-checkout add --stdin <<'PATTERNS'
/hardware/camera-mounts/LICENSE
/hardware/camera-mounts/NOTICE.md
/hardware/camera-mounts/licenses/
/hardware/camera-mounts/README.md
/hardware/camera-mounts/b601-camera-mounts/D405_305_Mount.step
/hardware/reBot_B601_DM/3D_Printed_Parts/01_BASE_Plate.step
PATTERNS
git -C "$dest" log -1 --format='reBot-DevArm at %h (%cs)'

dest=vendor/OrbbecSDK_ROS2
if [ ! -d "$dest/.git" ]; then
  git clone --depth 1 --filter=blob:none --no-checkout \
    https://github.com/orbbec/OrbbecSDK_ROS2.git "$dest"
  git -C "$dest" sparse-checkout init --no-cone
fi
select_revision "$dest" 95549d55840211dd1f3e5d8ccf6e2115b08dbb41
git -C "$dest" sparse-checkout add --stdin <<'PATTERNS'
/LICENSE
/orbbec_description/meshes/gemini305/
/orbbec_description/urdf/gemini_305.urdf.xacro
PATTERNS
git -C "$dest" log -1 --format='OrbbecSDK_ROS2 at %h (%cs)'
