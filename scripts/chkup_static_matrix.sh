#!/usr/bin/env bash
# ChkUp static analysis (steps 1-3) over the pairwise configurations and the Zephyr smp_svr
# samples, for several signatures, with parallel analysis builds (no board needed).
# usage: scripts/chkup_static_matrix.sh <outdir> <pairwise|samples|all> <sig>...
#   e.g. scripts/chkup_static_matrix.sh mcuboot-mldsa-exp/results/<date>_chkup_pairwise_static all \
#          mldsa44 rsa2048 ecdsa_p256 ed25519
# needs: <outdir>/pairwise.csv (scripts/chkup_pairwise.py), boot_conf/chkup_pw*.conf
# env JOBS: parallel builds (default 4)
# output: <outdir>/pairwise/<sig>/<pwNN>/, <outdir>/samples/<sig>/<scenario>/ (ufg.*, verdict.*),
#         <outdir>/build_failures.txt, <outdir>/static_run.log
set -uo pipefail
source "$(dirname "$0")/env.sh"
OUT=${1:?usage: $0 <outdir> <pairwise|samples|all> <sig>...}
WHAT=${2:?}
shift 2
SIGS=("$@")
[[ "$OUT" = /* ]] || OUT="$WS/$OUT"
JOBS=${JOBS:-4}
S="$EXP/scripts"
SAMPLES=(serial serial-console shell shell_mgmt fs raw-serial.fs direct_xip_withrevert)
exec > >(tee -a "$OUT/static_run.log") 2>&1
echo "chkup_static_matrix.sh $WHAT ${SIGS[*]} ($(date -Is)), JOBS=$JOBS"

# one build per line, run JOBS at a time; a failed build is listed, not fatal
run_builds() {  # stdin: one command per line
	xargs -P "$JOBS" -I{} bash -c '{} >/dev/null 2>&1 || echo "FAILED: {}" >>"'"$OUT"'/build_failures.txt"'
}

if [ "$WHAT" = pairwise ] || [ "$WHAT" = all ]; then
	mapfile -t PW < <(tail -n +2 "$OUT/pairwise.csv" | cut -d, -f1)
	declare -A LAY
	while IFS=, read -r name rest; do LAY[$name]=$(python3 -c "import csv,sys; r=[x for x in csv.DictReader(open('$OUT/pairwise.csv')) if x['config']=='$name'][0]; print(r['layout'])"); done < <(tail -n +2 "$OUT/pairwise.csv")
	echo "== pairwise: agent analysis builds (${#PW[@]}) $(date +%T)"
	for p in "${PW[@]}"; do
		[ -f "$BUILD/fota_v2_secure_${p}_callgraph/zephyr/zephyr.elf" ] ||
			echo "PART_LAYOUT=${LAY[$p]} $S/build_fota.sh v2 secure $p callgraph"
	done | run_builds
	echo "== pairwise: MCUboot analysis builds ($(( ${#PW[@]} * ${#SIGS[@]} ))) $(date +%T)"
	for sig in "${SIGS[@]}"; do for p in "${PW[@]}"; do
		[ -d "$BUILD/boot_${sig}_secure_all_chkup_${p}_callgraph/zephyr" ] ||
			echo "$S/build_boot.sh $sig secure_all chkup_$p callgraph"
	done; done | run_builds
	echo "== pairwise: analysis $(date +%T)"
	for sig in "${SIGS[@]}"; do for p in "${PW[@]}"; do
		d="$OUT/pairwise/$sig/$p"
		[ -f "$d/verdict.json" ] && continue
		mkdir -p "$(dirname "$d")"
		python3 "$S/chkup_chain.py" "$BUILD/fota_v2_secure_${p}_callgraph" \
			"$BUILD/boot_${sig}_secure_all_chkup_${p}_callgraph" --out "$d" >/dev/null 2>"$d.err" ||
			echo "analysis failed: $sig $p (see $d.err)"
		[ -s "$d.err" ] || rm -f "$d.err"
	done; done
fi

if [ "$WHAT" = samples ] || [ "$WHAT" = all ]; then
	echo "== samples: agent analysis builds (${#SAMPLES[@]}) $(date +%T)"
	for sc in "${SAMPLES[@]}"; do
		[ -f "$BUILD/smpsvr_${sc}_callgraph/zephyr/zephyr.elf" ] || echo "$S/build_sample.sh $sc callgraph"
	done | run_builds
	MODES=$(for sc in "${SAMPLES[@]}"; do "$S/build_sample.sh" --mode "$sc"; done | sort -u)
	echo "== samples: MCUboot analysis builds ($(( $(echo "$MODES" | wc -w) * ${#SIGS[@]} ))) $(date +%T)"
	for sig in "${SIGS[@]}"; do for m in $MODES; do
		[ -d "$BUILD/boot_${sig}_sample_boot_mode_${m}_callgraph/zephyr" ] ||
			echo "$S/build_boot.sh $sig sample_boot_mode_$m callgraph"
	done; done | run_builds
	echo "== samples: analysis $(date +%T)"
	for sig in "${SIGS[@]}"; do for sc in "${SAMPLES[@]}"; do
		m=$("$S/build_sample.sh" --mode "$sc")
		d="$OUT/samples/$sig/$sc"
		[ -f "$d/verdict.json" ] && continue
		mkdir -p "$(dirname "$d")"
		python3 "$S/chkup_chain.py" "$BUILD/smpsvr_${sc}_callgraph" "$BUILD/boot_${sig}_sample_boot_mode_${m}_callgraph" \
			--out "$d" >/dev/null 2>"$d.err" || echo "analysis failed: $sig $sc (see $d.err)"
		[ -s "$d.err" ] || rm -f "$d.err"
	done; done
fi
echo "done $(date -Is)"
