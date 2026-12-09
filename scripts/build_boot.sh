#!/usr/bin/env bash
# Build MCUboot for one signature configuration, optionally with extra config fragments.
# usage: scripts/build_boot.sh <conf> [extra...]   e.g. rsa2048, ecdsa_p256_psa measure
#   needs boot_conf/<conf>.conf (its "# KEY=" line names keys/<key>.pem)
#   and boot_conf/<extra>.conf
# output: build/boot_<conf>[_<extra>...]   (flash with: scripts/flash.sh boot <conf>[_<extra>...])
#         build/boot_<conf>[_<extra>...].build.log
set -euo pipefail
source "$(dirname "$0")/env.sh"

CONF=${1:?usage: $0 <conf> [extra...]}
shift
KEY=$(conf_get "$CONF" KEY)
CONFS="$EXP/boot_conf/$CONF.conf"
NAME="$CONF"
for extra in "$@"; do
	CONFS="$CONFS;$EXP/boot_conf/$extra.conf"
	NAME="${NAME}_$extra"
done
KEY_ARG=()
if [ "$KEY" != none ]; then
	KEY_ARG=(-DCONFIG_BOOT_SIGNATURE_KEY_FILE="\"$EXP/keys/$KEY.pem\"")
fi
# Last assignment of a symbol over the fragments (the value Kconfig ends up with)
frag_val() { IFS=";" read -r -a _f <<<"$CONFS"; grep -h "^$1=" "${_f[@]}" 2>/dev/null | tail -1 | cut -d= -f2; }
OVERLAYS="$PART_OVERLAY"
if [ "$(frag_val CONFIG_BOOT_ENCRYPT_IMAGE)" = y ]; then  # key + AES size from boot_conf/<conf>.conf
	KEY_ARG+=(-DCONFIG_BOOT_ENCRYPTION_KEY_FILE="\"$EXP/keys/$(conf_get "$CONF" ENC).pem\"")
	[ "$(conf_get "$CONF" AES)" = 256 ] && KEY_ARG+=(-DCONFIG_BOOT_ENCRYPT_ALG_AES_256=y)
fi
[ "$(frag_val CONFIG_ENTROPY_GENERATOR)" = y ] && OVERLAYS="$OVERLAYS;$EXP/boot_conf/secure.overlay"
# swap-move / swap-offset need a different slot layout (boot_conf/layout_*.overlay)
LAYOUT=${PART_LAYOUT:-}
if [ -z "$LAYOUT" ]; then
	if [ "$(frag_val CONFIG_BOOT_SWAP_USING_MOVE)" = y ]; then LAYOUT=move
	elif [ "$(frag_val CONFIG_BOOT_SWAP_USING_OFFSET)" = y ]; then LAYOUT=offset; fi
fi
if [ -n "$LAYOUT" ] && [ "$LAYOUT" != default ]; then OVERLAYS="$OVERLAYS;$EXP/boot_conf/layout_$LAYOUT.overlay"; fi

B="${BOARD_OVERRIDE:-$BOARD}"   # another board: ChkUp corpus builds (scripts/chkup_binrecog.py)
if [ "$B" != "$BOARD" ]; then
	NAME="${NAME}_$B"
	OVERLAYS="$EXP/apps/hello/drop_partitions.overlay;$OVERLAYS"
fi
mkdir -p "$BUILD"
west build -p -b "$B" "$MCUBOOT/boot/zephyr" -d "$BUILD/boot_$NAME" -- \
	-DEXTRA_DTC_OVERLAY_FILE="$OVERLAYS" \
	-DEXTRA_CONF_FILE="$CONFS" \
	"${KEY_ARG[@]}" \
	2>&1 | tee "$BUILD/boot_$NAME.build.log"
