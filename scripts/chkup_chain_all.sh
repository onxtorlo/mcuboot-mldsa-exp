#!/usr/bin/env bash
# Full-chain ChkUp run for the board, all signature configurations:
#   ML-DSA-65            every variant, alert PoCs + negative PoCs
#   ML-DSA-44, ML-DSA-87 every variant, alert PoCs (+ baseline)
#   RSA-2048, ECDSA-P256, Ed25519 (MCUboot default backends): full + stock, alert + negative PoCs
# then the stripped-image recognition for each, and report.md.
# usage: scripts/chkup_chain_all.sh <outdir>      e.g. mcuboot-mldsa-exp/results/2026-12-08_chkup_fullchain
set -uo pipefail
source "$(dirname "$0")/env.sh"
OUT=${1:?usage: $0 <outdir>}
[[ "$OUT" = /* ]] || OUT="$WS/$OUT"
mkdir -p "$OUT"
S="$EXP/scripts"
echo "start $(date -Is)" >>"$OUT/all.log"

"$S/chkup_chain.sh" mldsa65 "$OUT/mldsa65" --board --negative
for c in mldsa44 mldsa87; do "$S/chkup_chain.sh" "$c" "$OUT/$c" --board; done
for c in rsa2048 ecdsa_p256 ed25519; do "$S/chkup_chain.sh" "$c" "$OUT/$c" --board --negative full stock; done
for c in mldsa65 mldsa44 mldsa87 rsa2048 ecdsa_p256 ed25519; do
	"$S/chkup_chain_binrecog.sh" "$c" "$OUT/$c" 2>&1 | tee -a "$OUT/all.log"
done
python3 "$S/chkup_chain_report.py" "$OUT"/mldsa65 "$OUT"/mldsa44 "$OUT"/mldsa87 "$OUT"/rsa2048 \
	"$OUT"/ecdsa_p256 "$OUT"/ed25519 --out "$OUT/report.md"
echo "end $(date -Is)" >>"$OUT/all.log"
