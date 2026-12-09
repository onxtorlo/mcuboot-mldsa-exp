#!/usr/bin/env python3
"""Summarise scripts/chkup_static_matrix.sh: static verdicts vs the expected verdicts of
pairwise.csv (per property, per signature), the mismatches, and the Zephyr sample table.

usage: scripts/chkup_static_summary.py <outdir>
output: <outdir>/summary.md, agreement.csv, mismatches.csv, samples.csv
"""
import csv
import json
import os
import sys
from collections import defaultdict

PROPS = ["authenticity", "integrity", "freshness", "compatibility", "P5_unsigned_field_use",
         "P6_rollback_value_protection", "P7_client_gated_check", "P8_agent_boot_consistency"]
SHORT = {"authenticity": "진위", "integrity": "무결성", "freshness": "최신성", "compatibility": "호환성",
         "P5_unsigned_field_use": "P5", "P6_rollback_value_protection": "P6", "P7_client_gated_check": "P7",
         "P8_agent_boot_consistency": "P8"}


def word(v):
    w = v.split(" ")[0].rstrip(",")
    return "n/a" if w.startswith("n/a") else w


def main():
    out = sys.argv[1]
    cfg = {r["config"]: r for r in csv.DictReader(open(os.path.join(out, "pairwise.csv")))}
    sigs = sorted(os.listdir(os.path.join(out, "pairwise"))) if os.path.isdir(os.path.join(out, "pairwise")) else []
    agree = defaultdict(lambda: [0, 0])  # (sig, prop) -> [match, total]
    mism, missing, incomplete = [], [], []
    for sig in sigs:
        for name in sorted(cfg):
            p = os.path.join(out, "pairwise", sig, name, "verdict.json")
            if not os.path.exists(p):
                missing.append((sig, name))
                continue
            j = json.load(open(p))
            if not j.get("ufg_complete"):
                incomplete.append((sig, name))
            for prop in PROPS:
                got = word(j["verdict"][prop]["verdict"])
                exp = cfg[name][f"expect_{prop}"]
                agree[(sig, prop)][1] += 1
                if got == exp:
                    agree[(sig, prop)][0] += 1
                else:
                    mism.append({"sig": sig, "config": name, "property": prop, "expected": exp, "got": got,
                                 "detail": j["verdict"][prop]["verdict"]})
    with open(os.path.join(out, "agreement.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["sig", "property", "match", "total"])
        for (sig, prop), (m, t) in sorted(agree.items()):
            w.writerow([sig, prop, m, t])
    with open(os.path.join(out, "mismatches.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["sig", "config", "property", "expected", "got", "detail"])
        w.writeheader()
        w.writerows(mism)

    md = ["# Static ChkUp over pairwise configurations and Zephyr samples", ""]
    if sigs:
        md += ["## Pairwise: static verdict = expected verdict", "",
               "| signature | " + " | ".join(SHORT[p] for p in PROPS) + " | all |",
               "|---|" + "---|" * (len(PROPS) + 1)]
        for sig in sigs:
            cells, tm, tt = [], 0, 0
            for prop in PROPS:
                m, t = agree[(sig, prop)]
                tm, tt = tm + m, tt + t
                cells.append(f"{m}/{t}")
            md.append(f"| {sig} | " + " | ".join(cells) + f" | {tm}/{tt} ({100 * tm / tt:.1f}%) |" if tt else "")
        md += ["", f"analyses missing: {len(missing)}; UFG incomplete: {len(incomplete)}", ""]
        by = defaultdict(list)
        for x in mism:
            by[(x["property"], x["expected"], x["got"])].append(f"{x['sig']}:{x['config']}")
        md += ["## Mismatches, grouped", "", "| property | expected | got | count | where (sig:config) |",
               "|---|---|---|---|---|"]
        for (prop, e, g), where in sorted(by.items(), key=lambda kv: -len(kv[1])):
            md.append(f"| {SHORT[prop]} | {e} | {g} | {len(where)} | {', '.join(where[:12])}"
                      f"{' …' if len(where) > 12 else ''} |")
        md.append("")
        dist = defaultdict(lambda: defaultdict(int))
        for sig in sigs:
            for name in cfg:
                p = os.path.join(out, "pairwise", sig, name, "verdict.json")
                if os.path.exists(p):
                    j = json.load(open(p))
                    for prop in PROPS:
                        dist[prop][word(j["verdict"][prop]["verdict"])] += 1
        md += ["## Pairwise: verdict counts (all signatures)", "", "| property | verdicts |", "|---|---|"]
        md += [f"| {SHORT[p]} | " + ", ".join(f"{k} {v}" for k, v in sorted(dist[p].items())) + " |" for p in PROPS]
        md.append("")

    sdir = os.path.join(out, "samples")
    if os.path.isdir(sdir):
        rows = []
        for sig in sorted(os.listdir(sdir)):
            for sc in sorted(os.listdir(os.path.join(sdir, sig))):
                p = os.path.join(sdir, sig, sc, "verdict.json")
                if not os.path.exists(p):
                    continue
                j = json.load(open(p))
                rows.append({"sig": sig, "scenario": sc, "ufg_complete": j.get("ufg_complete"),
                             "self_confirm": j.get("self_confirm"),
                             **{p_: word(j["verdict"][p_]["verdict"]) for p_ in PROPS},
                             "alerts": len(j["alerts"])})
        if rows:
            with open(os.path.join(out, "samples.csv"), "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0]))
                w.writeheader()
                w.writerows(rows)
            md += ["## Zephyr smp_svr samples: static verdicts", "",
                   "| signature | scenario | UFG | self-confirm | " + " | ".join(SHORT[p] for p in PROPS) + " | alerts |",
                   "|---|---|---|---|" + "---|" * (len(PROPS) + 1)]
            md += [f"| {r['sig']} | {r['scenario']} | {'ok' if r['ufg_complete'] else 'incomplete'} | "
                   f"{'yes' if r['self_confirm'] else 'no'} | " + " | ".join(r[p] for p in PROPS) + f" | {r['alerts']} |"
                   for r in rows]
    open(os.path.join(out, "summary.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md[:40]))


if __name__ == "__main__":
    main()
