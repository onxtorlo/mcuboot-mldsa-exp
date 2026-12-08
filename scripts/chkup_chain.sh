#!/usr/bin/env bash
# ChkUp over the full update chain (update agent + MCUboot), end to end, per variant:
# build -> steps 1-3 (scripts/chkup_chain.py) -> step 4 on the board (chkup_chain_validate.py).
# usage: scripts/chkup_chain.sh <conf> <outdir> [--board] [--negative] [--alerts-only-board] [variant...]
#   conf      boot_conf/<conf>.conf (signature), e.g. mldsa65
#   outdir    relative to the west workspace, e.g. mcuboot-mldsa-exp/results/<date>_chkup_chain
#   variant   name from the table below; default: all
#   --board   run step 4; --negative: also PoCs for properties without an alert
# output: <outdir>/static/<variant>/ (ufg.*, verdict.*), poc/<variant>/, run.log
set -uo pipefail
source "$(dirname "$0")/env.sh"

# variant -> "boot fragments | agent fragments" (boot_conf/*.conf | apps/fota/*.conf or chkup_app_*)
declare -A VAR=(
	[full]="secure_all secure_hwdgp | secure"
	[stock]=" | stock"
	[nodgp]="secure_all | secure"
	[swdgp]="secure_all chkup_swdgp | secure"
	[nouuid]="secure_all secure_hwdgp chkup_nouuid | secure"
	[noprecheck]="secure_all secure_hwdgp | secure noprecheck"
	[nouuid_noprecheck]="secure_all secure_hwdgp chkup_nouuid | secure noprecheck"
	[nodgp_noprecheck]="secure_all | secure noprecheck"
	[noenc]="secure_all secure_hwdgp chkup_noenc | secure"
	[noval0]="secure_all secure_hwdgp chkup_noval0 | secure"
	[noallow]="secure_all secure_hwdgp chkup_noallow | secure"
	[allowperm]="secure_all secure_hwdgp | secure allowperm"
	[overwrite]="secure_all secure_hwdgp chkup_overwrite | secure overwrite"
	[modemismatch]="secure_all secure_hwdgp | secure modeoffset"
)
ORDER=(full stock nodgp swdgp nouuid noprecheck nouuid_noprecheck nodgp_noprecheck noenc noval0 noallow
	allowperm overwrite modemismatch)

CONF=${1:?usage: $0 <conf> <outdir> [--board] [--negative] [variant...]}
OUT=${2:?}
shift 2
BOARD_RUN=0
NEG=()
VARIANTS=()
for x in "$@"; do
	case "$x" in
	--board) BOARD_RUN=1 ;;
	--negative) NEG=(--negative) ;;
	*) VARIANTS+=("$x") ;;
	esac
done
[ ${#VARIANTS[@]} -gt 0 ] || VARIANTS=("${ORDER[@]}")
[[ "$OUT" = /* ]] || OUT="$WS/$OUT"
mkdir -p "$OUT/static" "$OUT/poc"
exec > >(tee -a "$OUT/run.log") 2>&1
echo "chkup_chain.sh $CONF $* ($(date -Is))"

app_builds() {  # $1 = agent fragments; builds v1 v2 v3 v4 other (+ v2 callgraph) once per run
	local frags=($1) name
	name=$(IFS=_; echo "${frags[*]}")
	# agent images do not depend on the signature: reuse them across runs until a source changes
	local mark="$BUILD/.chkup_app_$name"
	if [ ! -f "$mark" ] || [ -n "$(find "$EXP/apps/fota" "$EXP/boot_conf" -newer "$mark" -type f | head -1)" ]; then
		for t in v1 v2 v3; do "$EXP/scripts/build_fota.sh" "$t" "${frags[@]}" >/dev/null 2>&1 || return 1; done
		SELFTEST_FAIL=1 "$EXP/scripts/build_fota.sh" v4 "${frags[@]}" >/dev/null 2>&1 || return 1
		BOARD_OVERRIDE=nucleo_f429zi "$EXP/scripts/build_fota.sh" other "${frags[@]}" >/dev/null 2>&1 || return 1
		"$EXP/scripts/build_fota.sh" v2 "${frags[@]}" callgraph >/dev/null 2>&1 || return 1
		touch "$mark"
	fi
	echo "$name"
}

for v in "${VARIANTS[@]}"; do
	spec=${VAR[$v]:-}
	[ -n "$spec" ] || { echo "unknown variant $v"; continue; }
	bfr=$(echo "${spec%%|*}" | xargs)
	afr=$(echo "${spec##*|}" | xargs)
	read -r -a BF <<<"$bfr"
	BNAME="$CONF"
	for f in "${BF[@]}"; do BNAME+="_$f"; done
	echo "== $v (boot_$BNAME + agent $afr) $(date +%T)"
	if ! APPVAR=$(app_builds "$afr"); then
		echo "   agent build failed"
		continue
	fi
	"$EXP/scripts/build_boot.sh" "$CONF" "${BF[@]}" callgraph >/dev/null 2>&1 ||
		echo "   boot analysis build did not link (see build/boot_${BNAME}_callgraph.build.log)"
	if ! python3 "$EXP/scripts/chkup_chain.py" "$BUILD/fota_v2_${APPVAR}_callgraph" "$BUILD/boot_${BNAME}_callgraph" \
		--out "$OUT/static/$v" | sed -n '/^| property/,$p'; then
		echo "   static analysis failed"
		continue
	fi
	[ $BOARD_RUN = 1 ] || continue
	if ! "$EXP/scripts/build_boot.sh" "$CONF" "${BF[@]}" >/dev/null 2>&1; then
		echo "   boot build failed -> no board validation"
		echo "build failed" >"$OUT/static/$v/not_flashable"
		continue
	fi
	ENC=()
	grep -q "^CONFIG_BOOT_ENCRYPT_IMAGE=y" "$BUILD/boot_$BNAME/zephyr/.config" && ENC=(--enc)
	rm -rf "$OUT/poc/$v"
	python3 "$EXP/scripts/chkup_chain_validate.py" "$CONF" "$BNAME" "$APPVAR" "$OUT/static/$v/verdict.json" \
		"$OUT/poc/$v" "${NEG[@]}" "${ENC[@]}" || echo "   board validation incomplete"
done
echo "done $(date -Is)"
