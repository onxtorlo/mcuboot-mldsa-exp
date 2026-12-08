#!/usr/bin/env python3
"""report.md for scripts/chkup_chain.sh runs (one or more signature configurations).

usage: scripts/chkup_chain_report.py <outdir>...   (each made by chkup_chain.sh <conf> <outdir>)
       --title <text> --out <file>
Reads static/<variant>/verdict.json, poc/<variant>/validation.csv + counts.json, and
binrecog/<setting>/binrecog.json if present.
"""
import argparse
import csv
import json
import os

PROPS = ["authenticity", "integrity", "freshness", "compatibility", "P5_unsigned_field_use",
         "P6_rollback_value_protection", "P7_client_gated_check", "P8_agent_boot_consistency"]
SHORT = {"authenticity": "auth", "integrity": "integ", "freshness": "fresh", "compatibility": "compat",
         "P5_unsigned_field_use": "P5", "P6_rollback_value_protection": "P6", "P7_client_gated_check": "P7",
         "P8_agent_boot_consistency": "P8"}


def word(v):
    w = v.split(" ")[0].rstrip(",")
    return w if w == "ok" else f"**{w}**"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--title", default="ChkUp over the full update chain")
    ap.add_argument("--out")
    a = ap.parse_args()
    md = [f"# {a.title}", ""]
    tot = {"TP": 0, "FP": 0, "TN": 0, "FN": 0}
    per_case = []
    for d in a.dirs:
        conf = os.path.basename(os.path.normpath(d))
        md += [f"## {conf}", "", "### Static verdicts (steps 1-3)", "",
               "| variant | UFG | " + " | ".join(SHORT[p] for p in PROPS) + " | alerts |",
               "|---|---|" + "---|" * len(PROPS) + "---|"]
        static = os.path.join(d, "static")
        variants = sorted(os.listdir(static)) if os.path.isdir(static) else []
        order = ["full", "stock", "nodgp", "swdgp", "nouuid", "noprecheck", "nouuid_noprecheck",
                 "nodgp_noprecheck", "noenc", "noval0", "noallow", "allowperm", "overwrite", "modemismatch"]
        variants.sort(key=lambda v: order.index(v) if v in order else 99)
        for v in variants:
            p = os.path.join(static, v, "verdict.json")
            if not os.path.exists(p):
                continue
            j = json.load(open(p))
            vd = j["verdict"]
            md.append(f"| {v} | {'ok' if j.get('ufg_complete') else '**incomplete**'} | " +
                      " | ".join(word(vd[p]["verdict"]) for p in PROPS) + f" | {len(j['alerts'])} |")
        md += ["", "### Board validation (step 4)", "",
               "| variant | baseline | alerts | TP | FP | negative | TN | FN |", "|---|---|---|---|---|---|---|---|"]
        for v in variants:
            c = os.path.join(d, "poc", v, "counts.json")
            if not os.path.exists(c):
                nf = os.path.exists(os.path.join(static, v, "not_flashable"))
                md.append(f"| {v} | {'not flashable' if nf else '-'} | | | | | | |")
                continue
            k = json.load(open(c))
            for x in tot:
                tot[x] += k[x]
            md.append(f"| {v} | {k['baseline']} | {k['TP'] + k['FP']} | {k['TP']} | {k['FP']} | "
                      f"{k['TN'] + k['FN']} | {k['TN']} | {k['FN']} |")
            for r in csv.DictReader(open(os.path.join(d, "poc", v, "validation.csv"))):
                per_case.append((conf, v, r))
        md.append("")
        br = os.path.join(d, "binrecog")
        if os.path.isdir(br):
            md += ["### Stripped-image recognition (hybrid step 2)", "",
                   "| setting | functions | top-1 (features) | top-5 | DFG-confirmed correct | DFG wrong |",
                   "|---|---|---|---|---|---|"]
            for s in sorted(os.listdir(br)):
                f = os.path.join(br, s, "binrecog.json")
                if os.path.exists(f):
                    sm = json.load(open(f))["summary"]
                    md.append(f"| {s} | {sm['evaluated']} | {sm['top1_feature']} | {sm['top5_feature']} | "
                              f"{sm['dfg_confirmed_correct']} | {sm['dfg_confirmed_wrong']} |")
            md.append("")
    n_al = tot["TP"] + tot["FP"]
    n_neg = tot["TN"] + tot["FN"]
    md += ["## Totals", "",
           f"- TP {tot['TP']}, FP {tot['FP']}, TN {tot['TN']}, FN {tot['FN']}",
           f"- alert precision TP/(TP+FP): {tot['TP']}/{n_al}" + (f" = {100 * tot['TP'] / n_al:.1f}%" if n_al else ""),
           f"- negative-check misses FN/(TN+FN): {tot['FN']}/{n_neg}" +
           (f" = {100 * tot['FN'] / n_neg:.1f}%" if n_neg else ""), "",
           "## Cases", "",
           "| conf | variant | case | channel | property | alert | observed | refused by | result |",
           "|---|---|---|---|---|---|---|---|---|"]
    md += [f"| {c} | {v} | {r['case']} | {r['channel']} | {r['property']} | {r['alert']} | {r['observed']} | "
           f"{r['refused_by']} | {r['result']} |" for c, v, r in per_case]
    text = "\n".join(md) + "\n"
    if a.out:
        open(a.out, "w").write(text)
    else:
        print(text)


if __name__ == "__main__":
    main()
