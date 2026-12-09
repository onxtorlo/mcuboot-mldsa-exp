#!/usr/bin/env bash
# Build one official Zephyr smp_svr scenario (samples/subsys/mgmt/mcumgr/smp_svr/sample.yaml)
# for this board, as the sample defines it, plus the MCUboot mode that sysbuild would pair
# with it (Zephyr 4.4 sysbuild default: swap using offset).
# Only what the board needs is added: the slot layout of that mode and the UART for SMP
# (apps/fota/app.overlay: code partition = slot0, zephyr,uart-mcumgr = usart1).
# usage: scripts/build_sample.sh <scenario> [fragment...]   e.g. serial callgraph
#        scripts/build_sample.sh --mode <scenario>          prints the MCUboot mode
# scenarios (UART only): serial serial-console shell shell_mgmt fs raw-serial.fs
#                        direct_xip_withrevert ram_load ram_load.serial ram_load_revert.serial
# output: build/smpsvr_<scenario>[_<fragment>...]
set -euo pipefail
source "$(dirname "$0")/env.sh"

if [ "${1:-}" = --mode ]; then PRINT_MODE=1; shift; fi
SC=${1:?usage: $0 <scenario> [fragment...]}
shift
SRC="$WS/zephyr/samples/subsys/mgmt/mcumgr/smp_svr"
SUFFIX=
MODE=offset
case "$SC" in
serial) EXTRA_CONF="serial.conf" ;;
serial-console) EXTRA_CONF="serial-console.conf" ;;
shell) EXTRA_CONF="shell.conf" ;;
shell_mgmt) EXTRA_CONF="shell-mgmt.conf" ;;
fs) EXTRA_CONF="fs.conf" ;;
raw-serial.fs) EXTRA_CONF="raw-serial.conf;fs.conf" ;;
direct_xip_withrevert) EXTRA_CONF="serial.conf"; MODE=dxip_revert ;;
ram_load) EXTRA_CONF=""; SUFFIX=ram_load; MODE=ramload ;;
ram_load.serial) EXTRA_CONF="serial.conf"; SUFFIX=ram_load; MODE=ramload ;;
ram_load_revert.serial) EXTRA_CONF="serial.conf"; SUFFIX=ram_load; MODE=ramload_revert ;;
*) echo "unknown scenario $SC" >&2; exit 1 ;;
esac
if [ -n "${PRINT_MODE:-}" ]; then echo "$MODE"; exit 0; fi

CONFS=""
for c in ${EXTRA_CONF//;/ }; do CONFS="$CONFS;$SRC/$c"; done
CONFS="$CONFS;$EXP/boot_conf/sample_app_mode_$MODE.conf"
NAME="smpsvr_$SC"
for f in "$@"; do CONFS="$CONFS;$EXP/boot_conf/$f.conf"; NAME="${NAME}_$f"; done
OVERLAYS="$PART_OVERLAY;$EXP/apps/fota/app.overlay"
[ "$MODE" = offset ] && OVERLAYS="$OVERLAYS;$EXP/boot_conf/layout_offset.overlay"
ARGS=(-DEXTRA_CONF_FILE="${CONFS#;}" -DEXTRA_DTC_OVERLAY_FILE="$OVERLAYS")
[ -n "$SUFFIX" ] && ARGS+=(-DFILE_SUFFIX="$SUFFIX")

# littlefs (fs scenarios) is in the manifest allowlist; pass it explicitly in case the
# workspace was set up before it was added
[ -d "$WS/modules/fs/littlefs" ] && ARGS+=(-DZEPHYR_EXTRA_MODULES="$WS/modules/fs/littlefs")
west build -p -b "$BOARD" "$SRC" -d "$BUILD/$NAME" -- "${ARGS[@]}" 2>&1 | tee "$BUILD/$NAME.build.log"
