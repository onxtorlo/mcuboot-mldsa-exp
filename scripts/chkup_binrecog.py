#!/usr/bin/env python3
"""ChkUp step 2 on stripped firmware (the hybrid part): recognise verification functions
in a stripped MCU image the way ChkUp does for router binaries, then score the result
against the symbols the analysis normally has.

  1. functions of the stripped ELF: angr CFGFast (Thumb, Cortex-M), no symbols
  2. syntactic + structural features per function, ChkUp's enabled feature set
     (configs/vuln_corpus_config.yml: cfg_*, cg_*, inst_*; the data_* features stay off,
     as in the open-source release), ARM instruction classes via capstone
  3. ChkUp's relative distance (score_calculation.py: mean over features of
     |a-b|/max(a,b)) between every corpus function and every target function -> top 5
  4. DFG isomorphism (dfg_isomorphism.py) on the top 5: ChkUp builds an angr VFG and calls
     DiGraphMatcher.is_isomorphic(); here the DFG is built from VEX IR (def-use of
     temporaries, registers and memory within the function, nodes labelled by operation),
     because VFG does not finish on Cortex-M images. Exact isomorphism, with a
     Weisfeiler-Lehman hash in place of it above 600 nodes.
  The corpus is a reference build with symbols: public library / MCUboot / Zephyr code
  built with its default configuration (an analyst can do that; the vendor's exact
  configuration is unknown). Target = the shipped (stripped) image of another configuration.

usage: scripts/chkup_binrecog.py <target.elf> <corpus.elf> --funcs f1,f2,... --out <dir>
       (the target ELF may keep its symbols: they are used only to score)
output: binrecog.json, binrecog.md
"""
import argparse
import json
import logging
import os
import subprocess
import tempfile
import time
from collections import Counter

import networkx as nx

logging.getLogger("angr").setLevel(logging.ERROR)
logging.getLogger("cle").setLevel(logging.ERROR)
logging.getLogger("pyvex").setLevel(logging.ERROR)

import angr  # noqa: E402

# ChkUp feature names (vuln_corpus_config.yml, enabled entries), computed for ARM
FEATURES = ["cfg_size", "cfg_avg_degree", "cfg_num_degree", "cfg_avg_loopintersize", "cfg_avg_loopsize",
            "cfg_avg_sccsize", "cfg_num_backedges", "cfg_num_loops", "cfg_num_loops_inter", "cfg_num_scc",
            "cfg_sum_loopintersize", "cfg_sum_loopsize", "cfg_sum_sccsize", "cg_num_callees", "cg_num_callers",
            "cg_num_imported_callees", "cg_num_incalls", "cg_num_outcalls", "cg_num_imported_calls",
            "inst_avg_abs_dtransfer", "inst_avg_abs_arith", "inst_avg_abs_ctransfer", "inst_num_abs_dtransfer",
            "inst_num_abs_arith", "inst_num_abs_ctransfer", "inst_avg_total", "inst_avg_floatinst",
            "inst_avg_logic", "inst_avg_dtransfer", "inst_avg_arith", "inst_avg_cmp", "inst_avg_shift",
            "inst_avg_bitflag", "inst_avg_cndctransfer", "inst_avg_ctransfer", "inst_avg_misc",
            "inst_num_total", "inst_num_floatinst", "inst_num_logic", "inst_num_dtransfer", "inst_num_arith",
            "inst_num_cmp", "inst_num_shift", "inst_num_bitflag", "inst_num_cndctransfer", "inst_num_ctransfer",
            "inst_num_misc"]
# ARMv7-M instruction classes (ChkUp asm_const.py has the same groups for ARM)
CLS = {
    "dtransfer": {"ldr", "ldrb", "ldrh", "ldrsb", "ldrsh", "ldrd", "ldm", "ldmia", "ldmdb", "str", "strb", "strh",
                  "strd", "stm", "stmia", "stmdb", "push", "pop", "mov", "movs", "movw", "movt", "mvn", "mvns",
                  "ldrex", "strex", "adr"},
    "arith": {"add", "adds", "adc", "adcs", "sub", "subs", "sbc", "sbcs", "rsb", "rsbs", "mul", "muls", "mla",
              "mls", "umull", "smull", "umlal", "smlal", "udiv", "sdiv", "addw", "subw"},
    "logic": {"and", "ands", "orr", "orrs", "eor", "eors", "bic", "bics", "orn", "tst", "teq"},
    "shift": {"lsl", "lsls", "lsr", "lsrs", "asr", "asrs", "ror", "rors", "rrx"},
    "cmp": {"cmp", "cmn"},
    "bitflag": {"ubfx", "sbfx", "bfi", "bfc", "clz", "rbit", "rev", "rev16", "uxtb", "uxth", "sxtb", "sxth"},
    "ctransfer": {"b", "bl", "blx", "bx", "b.w"},
    "cndctransfer": {"cbz", "cbnz", "beq", "bne", "bhs", "blo", "bhi", "bls", "bge", "blt", "bgt", "ble", "bmi",
                     "bpl", "bcs", "bcc", "bvs", "bvc", "it", "ite", "itt", "itte", "ittt", "iteee", "itee",
                     "ittee", "itet", "tbb", "tbh"},
    "float": {"vldr", "vstr", "vmov", "vadd", "vsub", "vmul", "vdiv", "vcmp", "vcvt"},
}


def inst_class(mn):
    m = mn.split(".")[0]
    for c, s in CLS.items():
        if m in s or mn in s:
            return c
    if m.startswith("b") and len(m) <= 4 and m not in ("bic", "bics", "bfi", "bfc", "bkpt"):
        return "cndctransfer"
    return "misc"


def natural_loops(g, entry):
    if entry not in g:
        return [], []
    dom = nx.immediate_dominators(g, entry)

    def dominates(a, b):
        while b != a and dom.get(b) not in (None, b):
            b = dom[b]
        return a == b
    back = [(u, v) for u, v in g.edges() if dominates(v, u)]
    loops = []
    for u, v in back:
        body, stack = {v, u}, [u]
        while stack:
            n = stack.pop()
            for p in g.predecessors(n):
                if p not in body:
                    body.add(p)
                    stack.append(p)
        loops.append(body)
    return loops, back


def features(cfg, func):
    g = nx.DiGraph()
    for n in func.graph.nodes():
        g.add_node(n.addr)
    for a, b in func.graph.edges():
        g.add_edge(a.addr, b.addr)
    loops, back = natural_loops(g, func.addr)
    inter = [l for l in loops if any(l & m for m in loops if m is not l)]
    sccs = [c for c in nx.strongly_connected_components(g) if len(c) > 1]
    counts, total, nblocks = Counter(), 0, max(1, len(g))
    for blk in func.blocks:
        try:
            for ins in blk.capstone.insns:
                counts[inst_class(ins.mnemonic)] += 1
                total += 1
        except Exception:
            continue
    cg = cfg.kb.callgraph
    callees = list(cg.successors(func.addr)) if func.addr in cg else []
    callers = list(cg.predecessors(func.addr)) if func.addr in cg else []
    deg = [d for _, d in g.degree()]
    f = {
        "cfg_size": len(g), "cfg_avg_degree": (sum(deg) / len(deg)) if deg else 0, "cfg_num_degree": sum(deg),
        "cfg_num_backedges": len(back), "cfg_num_loops": len(loops), "cfg_num_loops_inter": len(inter),
        "cfg_sum_loopsize": sum(map(len, loops)), "cfg_sum_loopintersize": sum(map(len, inter)),
        "cfg_avg_loopsize": (sum(map(len, loops)) / len(loops)) if loops else 0,
        "cfg_avg_loopintersize": (sum(map(len, inter)) / len(inter)) if inter else 0,
        "cfg_num_scc": len(sccs), "cfg_sum_sccsize": sum(map(len, sccs)),
        "cfg_avg_sccsize": (sum(map(len, sccs)) / len(sccs)) if sccs else 0,
        "cg_num_callees": len(set(callees)), "cg_num_callers": len(set(callers)),
        "cg_num_imported_callees": 0, "cg_num_incalls": len(callers), "cg_num_outcalls": len(callees),
        "cg_num_imported_calls": 0,
    }
    abs_groups = {"dtransfer": ["dtransfer", "misc"], "arith": ["arith", "shift"],
                  "ctransfer": ["ctransfer", "cndctransfer"]}
    for k, parts in abs_groups.items():
        n = sum(counts[p] for p in parts)
        f[f"inst_num_abs_{k}"] = n
        f[f"inst_avg_abs_{k}"] = n / nblocks
    f["inst_num_total"], f["inst_avg_total"] = total, total / nblocks
    for c, key in (("float", "floatinst"), ("logic", "logic"), ("dtransfer", "dtransfer"), ("arith", "arith"),
                   ("cmp", "cmp"), ("shift", "shift"), ("bitflag", "bitflag"), ("cndctransfer", "cndctransfer"),
                   ("ctransfer", "ctransfer"), ("misc", "misc")):
        f[f"inst_num_{key}"] = counts[c]
        f[f"inst_avg_{key}"] = counts[c] / nblocks
    return [float(f[k]) for k in FEATURES]


def rdist(a, b):
    """ChkUp score_calculation.relative_difference + relative_distance (mean)."""
    s = 0.0
    for x, y in zip(a, b):
        m = max(abs(x), abs(y))
        s += abs(x - y) / m if m else 0.0
    return s / len(a)


def dfg(proj, func):
    """Data-flow graph from VEX: one node per statement that defines or consumes a value,
    labelled by its operation; edges def -> use for temporaries (in block), registers and
    memory (last writer in address order over the function)."""
    g = nx.DiGraph()
    last_reg, last_mem, nid = {}, None, 0
    for blk in sorted(func.blocks, key=lambda b: b.addr):
        try:
            irsb = blk.vex
        except Exception:
            continue
        tmp_def = {}
        for st in irsb.statements:
            tag = st.tag
            if tag == "Ist_IMark" or tag == "Ist_AbiHint" or tag == "Ist_NoOp":
                continue
            nid += 1
            if tag == "Ist_WrTmp":
                e = st.data
                label = getattr(e, "op", None) or e.tag
                g.add_node(nid, label=str(label).replace("Iop_", ""))
                tmp_def[st.tmp] = nid
                if e.tag == "Iex_Get" and e.offset in last_reg:
                    g.add_edge(last_reg[e.offset], nid)
                if e.tag == "Iex_Load" and last_mem is not None:
                    g.add_edge(last_mem, nid)
            elif tag == "Ist_Put":
                g.add_node(nid, label="Put")
                last_reg[st.offset] = nid
            elif tag == "Ist_Store":
                g.add_node(nid, label="Store")
                last_mem = nid
            elif tag == "Ist_Exit":
                g.add_node(nid, label="Exit")
            else:
                g.add_node(nid, label=tag)
            for e in st.expressions:
                if getattr(e, "tag", "") == "Iex_RdTmp" and e.tmp in tmp_def and tmp_def[e.tmp] != nid:
                    g.add_edge(tmp_def[e.tmp], nid)
    return g


def iso(g1, g2, limit=600):
    if g1.number_of_nodes() != g2.number_of_nodes() or g1.number_of_edges() != g2.number_of_edges():
        return False, "size"
    if g1.number_of_nodes() > limit:
        h = nx.weisfeiler_lehman_graph_hash
        return h(g1, node_attr="label") == h(g2, node_attr="label"), "wl"
    gm = nx.algorithms.isomorphism.DiGraphMatcher(g1, g2, node_match=lambda a, b: a["label"] == b["label"])
    return gm.is_isomorphic(), "exact"


def load(path, strip):
    if strip:
        tmp = tempfile.NamedTemporaryFile(suffix=".elf", delete=False).name
        sdk = os.path.expanduser("~/zephyr-sdk-1.0.1/gnu/arm-zephyr-eabi/bin/arm-zephyr-eabi-strip")
        subprocess.run([sdk, "-s", "-o", tmp, path], check=True)
        path = tmp
    proj = angr.Project(path, auto_load_libs=False, load_debug_info=False)
    cfg = proj.analyses.CFGFast(normalize=True, function_prologues=True, data_references=True,
                                force_complete_scan=False, show_progressbar=False)
    if strip:
        os.remove(path)
    return proj, cfg


def symbols(path):
    from elftools.elf.elffile import ELFFile
    out = {}
    for s in ELFFile(open(path, "rb")).get_section_by_name(".symtab").iter_symbols():
        if s["st_info"]["type"] == "STT_FUNC" and s["st_value"]:
            out.setdefault(s["st_value"] & ~1, s.name)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target")
    ap.add_argument("corpus")
    ap.add_argument("--funcs", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--topk", type=int, default=5)
    a = ap.parse_args()
    t0 = time.time()
    names = [x for x in a.funcs.split(",") if x]

    cproj, ccfg = load(a.corpus, strip=False)
    csym = symbols(a.corpus)
    corpus = {}
    for addr, f in ccfg.kb.functions.items():
        n = csym.get(addr & ~1)
        if n in names and n not in corpus:
            corpus[n] = (features(ccfg, f), dfg(cproj, f), addr)
    tproj, tcfg = load(a.target, strip=True)
    tsym = symbols(a.target)  # ground truth only
    tfuncs = [(addr, f) for addr, f in tcfg.kb.functions.items() if not f.is_plt and not f.is_simprocedure
              and f.size and f.size >= 8]
    tfeat = {addr: features(tcfg, f) for addr, f in tfuncs}
    tobj = dict(tfuncs)
    t_loaded = time.time() - t0

    rows = []
    for n in names:
        truth = [ad for ad, nm in tsym.items() if nm == n]
        if n not in corpus:
            rows.append({"function": n, "in_corpus": False, "in_target": bool(truth)})
            continue
        cf, cg_, _ = corpus[n]
        ranked = sorted(tfeat.items(), key=lambda kv: rdist(cf, kv[1]))[:a.topk]
        cands = []
        recognised = None
        for rank, (addr, feat) in enumerate(ranked, 1):
            ok, how = iso(cg_, dfg(tproj, tobj[addr]))
            cands.append({"rank": rank, "addr": hex(addr), "truth": tsym.get(addr & ~1, "?"),
                          "rdist": round(rdist(cf, feat), 4), "dfg_iso": ok, "iso_mode": how})
            if ok and recognised is None:
                recognised = cands[-1]
        top1 = cands[0]["truth"] == n if cands else False
        in_topk = any(c["truth"] == n for c in cands)
        rows.append({"function": n, "in_corpus": True, "in_target": bool(truth),
                     "target_addr": hex(truth[0]) if truth else None,
                     "top1_feature_match": top1, "in_top5": in_topk,
                     "recognised": recognised["truth"] if recognised else None,
                     "recognised_correct": bool(recognised and recognised["truth"] == n),
                     "candidates": cands})
    present = [r for r in rows if r.get("in_corpus") and r.get("in_target")]
    summary = {
        "target": a.target, "corpus": a.corpus, "target_functions": len(tfuncs),
        "corpus_functions_found": len(corpus), "evaluated": len(present),
        "top1_feature": sum(r["top1_feature_match"] for r in present),
        "top5_feature": sum(r["in_top5"] for r in present),
        "dfg_confirmed_correct": sum(r["recognised_correct"] for r in present),
        "dfg_confirmed_wrong": sum(1 for r in present if r["recognised"] and not r["recognised_correct"]),
        "seconds_load": round(t_loaded, 1), "seconds_total": round(time.time() - t0, 1)}
    os.makedirs(a.out, exist_ok=True)
    json.dump({"summary": summary, "rows": rows}, open(os.path.join(a.out, "binrecog.json"), "w"), indent=1)
    md = [f"# Stripped-image recognition — {os.path.basename(os.path.dirname(os.path.dirname(a.target)))}", "",
          f"corpus: {a.corpus}", "", "| " + " | ".join(summary) + " |", "|" + "---|" * len(summary),
          "| " + " | ".join(str(v) for v in summary.values()) + " |", "",
          "| function | in target | top-1 (features) | in top-5 | DFG-isomorphic pick | correct |",
          "|---|---|---|---|---|---|"]
    for r in rows:
        if not r.get("in_corpus"):
            md.append(f"| {r['function']} | {r['in_target']} | (not in corpus build) | - | - | - |")
            continue
        md.append(f"| {r['function']} | {r['in_target']} | {r['top1_feature_match']} | {r['in_top5']} | "
                  f"{r['recognised'] or '-'} | {r['recognised_correct']} |")
    open(os.path.join(a.out, "binrecog.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md[:7]))


if __name__ == "__main__":
    main()
