#!/usr/bin/env bash
# Build the FOTA application (update agent), unsigned.
# usage: scripts/build_fota.sh <tag> [fragment...]   e.g. v1 secure
#   env BOARD_OVERRIDE=nucleo_f429zi: build for another board (ChkUp compatibility PoC)
#   env SELFTEST_FAIL=1: the image never confirms itself (revert PoC)
#   fragment = apps/fota/<fragment>.conf, else boot_conf/chkup_app_<fragment>.conf (ChkUp
#              variants), else boot_conf/<fragment>.conf (e.g. callgraph = analysis build)
# output: build/fota_<tag>[_<fragment>...]/zephyr/zephyr.bin
set -euo pipefail
source "$(dirname "$0")/env.sh"

TAG=${1:?usage: $0 <tag> [fragment...]}
shift
APP="$EXP/apps/fota"
CONFS="$APP/prj.conf"
NAME="fota_$TAG"
for f in "$@"; do
	if [ -f "$APP/$f.conf" ]; then CONFS="$CONFS;$APP/$f.conf"
	elif [ -f "$EXP/boot_conf/chkup_app_$f.conf" ]; then CONFS="$CONFS;$EXP/boot_conf/chkup_app_$f.conf"
	else CONFS="$CONFS;$EXP/boot_conf/$f.conf"; fi  # e.g. callgraph (analysis build)
	NAME="${NAME}_$f"
done
frag_val() { IFS=";" read -r -a _f <<<"$CONFS"; grep -h "^$1=" "${_f[@]}" 2>/dev/null | tail -1 | cut -d= -f2; }
OVERLAYS="$PART_OVERLAY;$APP/app.overlay"
[ "$(frag_val CONFIG_ENTROPY_GENERATOR)" = y ] && OVERLAYS="$OVERLAYS;$EXP/boot_conf/secure.overlay"
# slot layout of the device = the bootloader's (env PART_LAYOUT); without it, from the agent mode
LAYOUT=${PART_LAYOUT:-}
if [ -z "$LAYOUT" ]; then
	if [ "$(frag_val CONFIG_MCUBOOT_BOOTLOADER_MODE_SWAP_USING_MOVE)" = y ]; then LAYOUT=move
	elif [ "$(frag_val CONFIG_MCUBOOT_BOOTLOADER_MODE_SWAP_USING_OFFSET)" = y ]; then LAYOUT=offset; fi
fi
if [ -n "$LAYOUT" ] && [ "$LAYOUT" != default ]; then OVERLAYS="$OVERLAYS;$EXP/boot_conf/layout_$LAYOUT.overlay"; fi

B="${BOARD_OVERRIDE:-$BOARD}"
EXTRA=()
if [ "$B" != "$BOARD" ]; then
	NAME="${NAME}_$B"
	OVERLAYS="$EXP/apps/hello/drop_partitions.overlay;$OVERLAYS;$APP/other_board.overlay"
fi
if [ -n "${SELFTEST_FAIL:-}" ]; then EXTRA+=(-DAPP_SELFTEST_FAIL=1); fi
west build -p -b "$B" "$APP" -d "$BUILD/$NAME" -- \
	-DAPP_TAG="$TAG" -DCONF_FILE="$CONFS" -DEXTRA_DTC_OVERLAY_FILE="$OVERLAYS" "${EXTRA[@]}" \
	2>&1 | tee "$BUILD/$NAME.build.log"
