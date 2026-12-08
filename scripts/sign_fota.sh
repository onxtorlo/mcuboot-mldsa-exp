#!/usr/bin/env bash
# Sign a FOTA application build for the full update chain.
# usage: scripts/sign_fota.sh <conf> <build> <version> <seccnt> <out.bin> [option...]
#   conf     boot_conf/<conf>.conf: signing key (# KEY=), encryption key (# ENC=), AES size (# AES=)
#   build    build/<build>/zephyr/zephyr.bin, e.g. fota_v2_secure
#   options  enc         encrypt (upgrade images; the slot0 image is never encrypted)
#            noid        no vendor / class UUID TLVs
#            vid=<name>  cid=<name>   UUID names (default: this device)
#            load=<hex>  header load address (default 0x20000 = primary slot offset)
#            noload      no load address
#            key=<name>  sign with keys/<name>.pem instead of the conf key
#            norecord    no measured-boot record TLV (MCUboot with MEASURED_BOOT refuses such images)
#            anything else is passed to imgtool sign as is
set -euo pipefail
source "$(dirname "$0")/env.sh"

CONF=${1:?}
IN_BUILD=${2:?}
VER=${3:?}
CNT=${4:?}
OUT=${5:?}
shift 5
KEY=$(conf_get "$CONF" KEY)
read -r -a SIGN_ARGS <<<"$(conf_get "$CONF" SIGN)"
VID="mcuboot-mldsa-exp.local"
CID="$BOARD"
LOAD=0x20000
ENC=()
IDS=1
RECORD=1
EXTRA=()
for o in "$@"; do
	case "$o" in
	enc)
		ENC=(-E "$EXP/keys/$(conf_get "$CONF" ENC).pem" --save-enctlv)
		if [ "$(conf_get "$CONF" AES)" = 256 ]; then ENC+=(--encrypt-keylen 256); fi
		;;
	noid) IDS=0 ;;
	vid=*) VID=${o#vid=} ;;
	cid=*) CID=${o#cid=} ;;
	load=*) LOAD=${o#load=} ;;
	noload) LOAD= ;;
	key=*) KEY=${o#key=} ;;
	norecord) RECORD=0 ;;
	*) EXTRA+=("$o") ;;
	esac
done
ARGS=(-k "$EXP/keys/$KEY.pem" "${SIGN_ARGS[@]}" --header-size "$HDR_SIZE" --align 8
	--slot-size "$SLOT_SIZE" --max-sectors 6 --version "$VER" --security-counter "$CNT")
if [ $IDS = 1 ]; then ARGS+=(--vid "$VID" --cid "$CID"); fi
if [ -n "$LOAD" ]; then ARGS+=(--rom-fixed "$LOAD"); fi
if [ $RECORD = 1 ]; then ARGS+=(--boot-record app); fi
python "$IMGTOOL" sign "${ARGS[@]}" "${ENC[@]}" "${EXTRA[@]}" "$BUILD/$IN_BUILD/zephyr/zephyr.bin" "$OUT"
echo "signed: $OUT"
