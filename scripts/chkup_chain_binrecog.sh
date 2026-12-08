#!/usr/bin/env bash
# Hybrid step 2: recognise the verification functions in the stripped board images
# (MCUboot and the update agent of the "full" variant) with ChkUp's feature similarity +
# DFG isomorphism, against two corpora:
#   sameconf  the same configuration built for another board (nucleo_f429zi)
#   default   the public code in its default configuration (no secure_all / secure.conf)
# usage: scripts/chkup_chain_binrecog.sh <conf> <outdir>   (outdir of scripts/chkup_chain.sh)
# needs: build/boot_<conf>_secure_all, build/fota_v2_secure, build/fota_v2_stock,
#        build/fota_other_secure_nucleo_f429zi (made by chkup_chain.sh); builds the rest
# output: <outdir>/binrecog/<program>_<corpus>/binrecog.{json,md}
set -uo pipefail
source "$(dirname "$0")/env.sh"

CONF=${1:?usage: $0 <conf> <outdir>}
OUT=${2:?}
[[ "$OUT" = /* ]] || OUT="$WS/$OUT"
mkdir -p "$OUT/binrecog"

BOOT_FUNCS=tc_sha256_init,tc_sha256_update,tc_sha256_final,mbedtls_sha256_finish,psa_hash_finish,\
mcuboot_mldsa_verify,uECC_verify,ED25519_verify,mbedtls_rsa_public,bootutil_verify_sig,bootutil_img_validate,\
bootutil_img_hash,bootutil_find_key,bootutil_get_img_security_cnt,boot_nv_security_counter_get,\
boot_uuid_vid_match,boot_uuid_cid_match,boot_read_swap_state,bootutil_tlv_iter_begin,bootutil_tlv_iter_next,\
bootutil_tlv_iter_is_prot,boot_decrypt_key,boot_save_boot_status
AGENT_FUNCS=img_mgmt_upload,img_mgmt_upload_inspect,img_mgmt_vercmp,img_mgmt_state_write,flash_img_check,\
flash_img_buffered_write,running_security_counter,upload_check,boot_set_next,boot_write_img_confirmed,\
os_mgmt_reset,sys_reboot

[ -f "$BUILD/boot_${CONF}/zephyr/zephyr.elf" ] || "$EXP/scripts/build_boot.sh" "$CONF" >/dev/null 2>&1
[ -f "$BUILD/boot_${CONF}_secure_all_secure_hwdgp_nucleo_f429zi/zephyr/zephyr.elf" ] ||
	BOARD_OVERRIDE=nucleo_f429zi "$EXP/scripts/build_boot.sh" "$CONF" secure_all secure_hwdgp >/dev/null 2>&1
[ -f "$BUILD/fota_v2_stock/zephyr/zephyr.elf" ] || "$EXP/scripts/build_fota.sh" v2 stock >/dev/null 2>&1

run() {  # name target corpus funcs
	python3 "$EXP/scripts/chkup_binrecog.py" "$2" "$3" --funcs "$4" --out "$OUT/binrecog/$1" 2>/dev/null |
		sed -n '4p'
}
echo "== $CONF binrecog"
run boot_sameconf "$BUILD/boot_${CONF}_secure_all_secure_hwdgp/zephyr/zephyr.elf" \
	"$BUILD/boot_${CONF}_secure_all_secure_hwdgp_nucleo_f429zi/zephyr/zephyr.elf" "$BOOT_FUNCS"
run boot_default "$BUILD/boot_${CONF}_secure_all_secure_hwdgp/zephyr/zephyr.elf" "$BUILD/boot_${CONF}/zephyr/zephyr.elf" "$BOOT_FUNCS"
run agent_sameconf "$BUILD/fota_v2_secure/zephyr/zephyr.elf" \
	"$BUILD/fota_other_secure_nucleo_f429zi/zephyr/zephyr.elf" "$AGENT_FUNCS"
run agent_default "$BUILD/fota_v2_secure/zephyr/zephyr.elf" "$BUILD/fota_v2_stock/zephyr/zephyr.elf" "$AGENT_FUNCS"
