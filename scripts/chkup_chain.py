#!/usr/bin/env python3
"""ChkUp steps 1-3 over the whole update chain of the board, not only MCUboot.

Programs (analysis builds with boot_conf/callgraph.conf: .ci call graphs + GIMPLE dumps):
  agent  the running application = update agent (apps/fota: MCUmgr SMP over UART)
  boot   MCUboot
The new image is the agent program again (it confirms itself after the swap).

Step 1, execution path recovery (ChkUp 4.1 -> MCU):
  * entry finder: ChkUp scores web / shell / binary entries by update keywords. On the MCU
    the update entry is a command handler stored in a function-pointer table in flash
    (MCUmgr group handler tables). Every function found in a data object of the agent ELF is
    a candidate; names are scored with update keywords.
  * the update is a protocol, not one call chain: upload -> image state (test) -> reset are
    three handlers the client invokes in order (ChkUp: one CGI does upload..reboot).
  * indirect calls: dispatch goes through handler tables, k_work items and callback
    registrations instead of IPC strings. Two rules link them:
      R1 registration: a call that passes &obj, obj a data object holding function
         pointers, links the caller to those functions (k_work_submit(&reset_work) ...)
      R2 dispatch: an indirect call site with n arguments may reach every table function
         with n parameters (type-based, over-approximates)
  * program edges (UFG): agent writes the slot1 trailer (boot_request_upgrade) and resets
    (sys_reboot) -> boot main; boot do_boot -> agent main (new image) -> confirm
    (boot_write_img_confirmed) -> next boot reads image_ok. The trailer is the "IPC
    keyword": both ELFs carry boot_img_magic.
Step 2: key functions (ChkUp corpus + MCUboot + agent proprietary entries) whose result
  reaches a condition on a phase path (GIMPLE SSA tracing from chkup_analyze.py).
Step 3: per property a verdict per stage (agent pre-check / boot), then a chain verdict;
  P5, P6 as before; MCU additions P7 (agent check switched by a client request field) and
  P8 (agent and bootloader disagree on the update mode / slot layout).

usage: scripts/chkup_chain.py <agent analysis build> <boot analysis build> --out <dir>
output: ufg.json, ufg.md (phase trees), procedures.tsv, verdict.json, verdict.md
"""
import argparse
import json
import os
import re
import struct
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import callgraph_paths as cg  # noqa: E402
import chkup_analyze as ca  # noqa: E402

WS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# ---------------------------------------------------------------- program models
# category of a defined function, by source path (first match wins)
ROLES = {
    "boot": [("crypto", "/ext/"), ("own", "/mcuboot-mldsa/boot/"), ("own", "/bootloader/mcuboot/boot/"),
             ("crypto", "/modules/crypto/"), ("crypto", "/tf-psa-crypto/"), ("crypto", "/mbedtls/"),
             ("flash", "/drivers/flash/"), ("flash", "/subsys/storage/flash_map/")],
    "agent": [("own", "/apps/fota/"), ("own", "/samples/subsys/mgmt/mcumgr/"), ("own", "/subsys/mgmt/mcumgr/"), ("own", "/subsys/dfu/"),
              ("own", "/bootloader/mcuboot/boot/bootutil/"), ("own", "/subsys/retention/"),
              ("own", "/drivers/console/uart_mcumgr"), ("flash", "/subsys/storage/stream/"),
              ("flash", "/drivers/flash/"), ("flash", "/subsys/storage/flash_map/"),
              ("crypto", "/modules/crypto/"), ("crypto", "/tf-psa-crypto/"), ("crypto", "/mbedtls/"),
              ("reboot", "/subsys/os/reboot")],
}
GIMPLE_ROOTS = {
    "boot": ["/mcuboot-mldsa/boot/", "/bootloader/mcuboot/boot/"],
    "agent": ["/apps/fota/", "/samples/subsys/mgmt/mcumgr/", "/subsys/mgmt/mcumgr/", "/subsys/dfu/", "/bootloader/mcuboot/boot/",
              "/subsys/retention/", "/drivers/console/"],
}
# terminators (ChkUp rebootWords / writeWords; MCU names)
REBOOT = {"sys_reboot", "NVIC_SystemReset", "z_arch_reboot"}
WRITE = {"flash_img_buffered_write", "stream_flash_buffered_write", "flash_area_write", "flash_write"}
# slot trailer writers (MCUboot bootutil_public.c, linked into the agent too)
TRAILER = {"boot_request_upgrade", "boot_request_upgrade_multi", "boot_write_img_confirmed",
           "boot_write_img_confirmed_multi", "boot_set_next", "boot_set_pending_multi",
           "boot_set_confirmed_multi", "boot_write_magic", "boot_write_swap_info", "boot_write_image_ok"}
# entry finder keywords: (phase, {keyword: score})
PHASE_KEYS = [
    ("upload", {"upload": 5, "dfu": 3, "fw": 2, "firmware": 2, "update": 2, "image": 1, "img": 1}),
    ("mark", {"state_write": 5, "test": 3, "pending": 3, "state": 2, "confirm": 1}),
    ("reset", {"reset": 5, "reboot": 5}),
]

# ---------------------------------------------------------------- corpus additions (agent)
# MCUboot functions are in ca.CORPUS. Agent side: Zephyr library + proprietary (app) entries.
AGENT_CORPUS = {
    # transfer integrity: SHA-256 of what was written vs the hash the client sent; the
    # reference value is not authenticated -> improper as an integrity verification
    "flash_img_check": ("integrity", False, "ret"),
    # img_mgmt's own downgrade check (zephyr_img_mgmt.c), run only if the client asks
    "img_mgmt_vercmp": ("freshness", True, "ret"),
    # apps/fota/src/upload_check.c (proprietary corpus, like ChkUp's vendor functions)
    "vercmp": ("freshness", True, "ret"),
    "running_security_counter": ("freshness", True, "ret"),
}
CORPUS_EXTRA_BOOT = {
    "boot_uuid_vid_match": ("compatibility", True, "ret"),
    "boot_uuid_cid_match": ("compatibility", True, "ret"),
}
# key calls only in a given caller (memcmp is everywhere): (caller, callee) -> entry
CONTEXT_CORPUS = {
    ("check_tlvs", "memcmp"): ("compatibility", True, "ret"),
}
PROPERTIES = ca.PROPERTIES


# ---------------------------------------------------------------- loading
def category(roles, title, defs):
    if title == "__indirect_call":
        return "indirect"
    name = cg.short(title)
    if name in REBOOT:
        return "reboot"
    loc = defs.get(title)
    if loc is None:
        return "undefined"
    if cg.SKIP_NAME.match(name) and name not in WRITE:
        return "skip"
    for cat, sub in roles:
        if sub in loc:
            return cat
    return "skip"


def load_gimple(build, roots):
    funcs = {}
    for root, _, files in os.walk(build):
        for fn in files:
            p = os.path.join(root, fn)
            if fn.endswith(".optimized"):
                src = open(p, errors="replace").read(4000)
                m = re.search(r"\[(/[^:\]]+\.c):\d+", src)
                path = m.group(1) if m else p
                if any(r in path for r in roots):
                    for f in ca.parse_gimple(p):
                        f.src = path
                        funcs[(p, f.name)] = f
    count = defaultdict(int)
    for f in funcs.values():
        count[ca.canon(f.name)] += 1
    for f in funcs.values():
        f.multi = count[ca.canon(f.name)] > 1
    return funcs


def elf_tables(elf_path):
    """Data objects that hold function pointers: name -> [function names]."""
    from elftools.elf.elffile import ELFFile
    elf = ELFFile(open(elf_path, "rb"))
    funcs, objs = {}, []
    for s in elf.get_section_by_name(".symtab").iter_symbols():
        t = s["st_info"]["type"]
        if t == "STT_FUNC":
            funcs[s["st_value"]] = s.name
        elif t == "STT_OBJECT" and s["st_size"] >= 4:
            objs.append((s.name, s["st_value"], s["st_size"]))
    secs = [(x["sh_addr"], x["sh_size"], x) for x in elf.iter_sections()
            if x["sh_addr"] and x["sh_type"] == "SHT_PROGBITS"]
    data = {}
    for a, n, x in secs:
        data[a] = (n, x.data())
    tables = {}
    for name, addr, size in objs:
        for a, (n, d) in data.items():
            if a <= addr < a + n:
                raw = d[addr - a: addr - a + size]
                fps = [funcs[w] for (w,) in struct.iter_unpack("<I", raw[: len(raw) // 4 * 4]) if w in funcs]
                if fps:
                    tables[name] = fps
                break
    symbols = {s.name for s in elf.get_section_by_name(".symtab").iter_symbols()}
    return tables, symbols


class Program:
    def __init__(self, kind, build):
        self.kind, self.build = kind, build
        self.defs, self.edges, _ = cg.load(build)
        self.funcs = load_gimple(build, GIMPLE_ROOTS[kind])
        self.tables, self.symbols = elf_tables(os.path.join(build, "zephyr/zephyr.elf"))
        self.roles = ROLES[kind]
        self.by_name = defaultdict(list)
        for f in self.funcs.values():
            self.by_name[ca.canon(f.name)].append(f)
        self.title = {cg.short(t): t for t in self.defs}  # short name -> canon title
        self.indirect_edges = self.resolve_indirect()

    def cat(self, title):
        return category(self.roles, title, self.defs)

    def arity(self, name):
        fs = self.by_name.get(name)
        return len(fs[0].params) if fs else None

    def resolve_indirect(self):
        """R1 registration edges and R2 dispatch edges (short names)."""
        table_funcs = {fn for fps in self.tables.values() for fn in fps}
        extra = defaultdict(set)
        for f in self.funcs.values():
            caller = ca.canon(f.name)
            for line, kind, d in f.stmts:
                if kind != "call":
                    continue
                lhs, callee, args = d
                for a in args:  # R1
                    m = re.match(r"&(\w+)$", a.strip())
                    if m and m.group(1) in self.tables:
                        for fn in self.tables[m.group(1)]:
                            extra[caller].add((fn, f"R1:{callee}(&{m.group(1)})"))
                if re.fullmatch(r"_\d+", callee):  # R2: call through an SSA pointer
                    n = len(args)
                    for fn in table_funcs:
                        if self.arity(fn) == n:
                            extra[caller].add((fn, f"R2:{n}args"))
        return extra

    def succ(self, short_name):
        t = self.title.get(short_name)
        out = []
        if t:
            out += [(cg.short(d), s) for d, s in self.edges.get(t, []) if d != "__indirect_call"]
        out += sorted(self.indirect_edges.get(short_name, ()))
        return out

    def short_cat(self, short_name):
        t = self.title.get(short_name)
        if short_name in REBOOT:
            return "reboot"
        return self.cat(t) if t else "undefined"


# ---------------------------------------------------------------- step 1
def find_entries(agent):
    cands = sorted({fn for fps in agent.tables.values() for fn in fps})
    found = {}
    for phase, keys in PHASE_KEYS:
        scored = []
        for fn in cands:
            if agent.short_cat(fn) != "own":
                continue
            low = fn.lower()
            score = sum(v for k, v in keys.items() if k in low)
            if score:
                scored.append((score, fn))
        scored.sort(key=lambda x: (-x[0], x[1]))
        found[phase] = {"entry": scored[0][1] if scored else None, "candidates": scored[:6]}
    return found


def walk(prog, entry, stop_at=(), max_nodes=4000):
    """DFS from entry over own code (+ resolved indirect edges); library calls are leaves.
    Returns {function: chain} and the tree lines."""
    chains, lines, seen = {}, [], set()

    def rec(fn, depth, chain, how):
        cat = prog.short_cat(fn)
        tag = {"own": "", "crypto": " [crypto]", "flash": " [flash]", "reboot": " [reboot]",
               "undefined": " [no definition]"}.get(cat, f" [{cat}]")
        if fn in WRITE:
            tag += " [write]"
        if fn in TRAILER:
            tag += " [trailer]"
        via = f"  <{how}>" if how and not how.startswith("/") else ""
        if fn in seen:
            lines.append(f"{'  ' * depth}{fn}{tag} (see above){via}")
            return
        if len(seen) > max_nodes:
            return
        seen.add(fn)
        chains[fn] = chain + [fn]
        lines.append(f"{'  ' * depth}{fn}{tag}{via}")
        if cat != "own" or fn in stop_at:
            return
        for dst, s in prog.succ(fn):
            if prog.short_cat(dst) == "skip" and dst not in WRITE:
                continue
            rec(dst, depth + 1, chain + [fn], s)

    rec(entry, 0, [], None)
    return chains, lines


def recover(agent, boot):
    entries = find_entries(agent)
    phases = {}
    for phase in ("upload", "mark", "reset"):
        e = entries[phase]["entry"]
        if e:
            ch, ln = walk(agent, e)
            phases[f"agent:{phase}"] = {"program": "agent", "entry": e, "chains": ch, "tree": ln}
    ch, ln = walk(boot, "main", stop_at={"do_boot"})
    phases["boot"] = {"program": "boot", "entry": "main", "chains": ch, "tree": ln}
    ch, ln = walk(agent, "main")
    phases["agent:confirm"] = {"program": "agent", "entry": "main", "chains": ch, "tree": ln}

    def has(ph, names):
        return sorted(n for n in names if n in phases.get(ph, {}).get("chains", {}))
    ipc = "boot_img_magic" in agent.symbols and "boot_img_magic" in boot.symbols
    edges = []
    up = phases.get("agent:upload", {}).get("chains", {})
    edges.append({"from": "agent:upload", "to": "slot1", "kind": "flash write", "via": has("agent:upload", WRITE)})
    edges.append({"from": "agent:mark", "to": "slot1 trailer", "kind": "IPC (trailer magic, swap type)",
                  "via": has("agent:mark", TRAILER), "shared_keyword": "boot_img_magic" if ipc else None})
    edges.append({"from": "agent:reset", "to": "boot:main", "kind": "reset", "via": has("agent:reset", REBOOT)})
    edges.append({"from": "boot:do_boot", "to": "agent:main", "kind": "jump (new image)",
                  "via": has("boot", {"do_boot"})})
    edges.append({"from": "agent:confirm", "to": "boot (next reset)", "kind": "IPC (image_ok)",
                  "via": has("agent:confirm", TRAILER)})
    complete = all(e["via"] for e in edges[:4]) and ipc
    phases["_self_confirm"] = bool(edges[4]["via"])
    return entries, phases, edges, complete, bool(up)


# ---------------------------------------------------------------- step 2
def key_calls(prog, on_path, corpus):
    procs = []
    callers = ca.callers_index(prog.funcs)
    for f in prog.funcs.values():
        fname = ca.canon(f.name)
        if fname not in on_path:
            continue
        for line, kind, d in f.stmts:
            if kind != "call":
                continue
            lhs, callee, args = d
            entry = corpus.get(ca.canon(callee)) or CONTEXT_CORPUS.get((fname, ca.canon(callee)))
            if not entry:
                continue
            prop, proper, how = entry
            seed_s, seed_r = set(), set()
            if how == "ret" and lhs:
                (seed_s.add(lhs) if ca.SSA.fullmatch(lhs) else seed_r.add(ca.store_root(lhs, f)))
            elif how != "ret" and how[1] < len(args) and ca.arg_root(args[how[1]], f):
                seed_r.add(ca.arg_root(args[how[1]], f))
            seed_r.discard(None)
            first, hops = ca.follow(prog.funcs, callers, f, seed_s, seed_r, set(), allowed=on_path,
                                    writer=(line, callee) if how != "ret" else None)
            procs.append({"property": prop, "key_function": ca.canon(callee), "proper": proper,
                          "caller": fname, "line": line, "reaches_condition": first is not None,
                          "first_condition": f"{first[0]}:{first[1]}: {first[2]}" if first else "",
                          "gate": request_gate(f, line, callee), "hops": hops})
    return procs


def gimple_cfg(path, fname):
    """Basic blocks of one function in a GIMPLE dump: {bb: (succs, [(line, text)])}."""
    blocks, cur, started = {}, None, False
    state = None  # None | "if" (waiting for the then-goto) | "else" (waiting for the else-goto)
    done = False  # current block ended by goto / return
    for raw in open(path, errors="replace"):
        raw = raw.rstrip("\n")
        if raw.startswith(";; Function "):
            if started:
                break
            started = raw.split()[2] == fname
            continue
        if not started:
            continue
        m = re.match(r"\s*<bb (\d+)>", raw)
        if m:
            nb = int(m.group(1))
            if cur is not None and not done:
                blocks[cur][0].append(nb)  # fall through
            cur, done, state = nb, False, None
            blocks[cur] = ([], [])
            continue
        if cur is None or done:
            continue
        mline = ca.LOC.search(raw)
        line = int(mline.group(1)) if mline else 0
        s = ca.LOC.sub("", raw).strip()
        g = re.search(r"goto <bb (\d+)>", s)
        if g:
            blocks[cur][0].append(int(g.group(1)))
            if state == "if":
                state = "then"
            else:
                done = True
            continue
        if s == "else":
            state = "else"
            continue
        if s.startswith("if ("):
            state = "if"
        if s.startswith("return"):
            done = True
        blocks[cur][1].append((line, s))
    return blocks


def control_deps(blocks, target_bb):
    """Blocks whose branch decides whether target_bb runs (post-dominance frontier)."""
    import networkx as nx
    g = nx.DiGraph()
    exit_n = -1
    for b, (succ, stmts) in blocks.items():
        g.add_node(b)
        for s in succ:
            g.add_edge(b, s)
        if not succ:
            g.add_edge(b, exit_n)
    if exit_n not in g:
        return set()
    ipdom = nx.immediate_dominators(g.reverse(copy=True), exit_n)
    deps = set()
    for b, (succ, _) in blocks.items():
        if len(set(succ)) < 2:
            continue
        for s in succ:  # walk the post-dominator tree from s up to ipdom(b)
            n = s
            while n != ipdom.get(b) and n in ipdom and n != exit_n:
                if n == target_bb:
                    deps.add(b)
                if ipdom[n] == n:
                    break
                n = ipdom[n]
    return deps


def request_gate(f, call_line, callee=None):
    """P7: the call is control dependent on a condition that tests a field of a parameter
    (a field of the client request)."""
    try:
        blocks = gimple_cfg(f.path, f.name)
    except OSError:
        blocks = {}
    fields = {}
    for line, kind, d in f.stmts:
        if kind == "assign":
            m = re.match(r"(\w+)_\d+\(D\)->(\w+)$", d[1].strip())
            if m:
                fields[d[0]] = f"{m.group(1)}->{m.group(2)}"
    target = next((b for b, (_, st) in blocks.items()
                   if any(ln == call_line and callee and callee in s for ln, s in st)), None)
    if target is None:
        return None
    deps, todo = set(), [target]  # transitive: a check inside "if (rc == 0)" inside "if (upgrade)"
    while todo:
        for b in control_deps(blocks, todo.pop()):
            if b not in deps:
                deps.add(b)
                todo.append(b)
    # an opt-in switch is a boolean request field (img_mgmt: _Bool upgrade); a gate on, say,
    # the chunk offset (off == 0) is part of every upload and does not make the check optional
    types = ssa_types(f.path, f.name)
    for b in sorted(deps):
        for ln, s in blocks[b][1]:
            if s.startswith("if ("):
                for v, field in fields.items():
                    if re.search(rf"(?<![\w.]){re.escape(v)}(?![\w.])", s) and types.get(v) == "_Bool":
                        return field
    return None


def ssa_types(path, fname):
    types, started = {}, False
    for raw in open(path, errors="replace"):
        if raw.startswith(";; Function "):
            if started:
                break
            started = raw.split()[2] == fname
            continue
        if started:
            if re.match(r"\s*<bb \d+>", raw):
                break
            m = re.match(r"\s+(.+?)\s+(\w+);$", raw.rstrip())
            if m:
                types[m.group(2)] = m.group(1)
    return types


def request_gate_nearest(f, call_line):
    """P7: the nearest condition before the call (approximate control dependence) tests a
    field of a parameter, i.e. a field of the client request."""
    defs = {}
    for line, kind, d in f.stmts:
        if kind == "assign":
            m = re.match(r"(\w+)_\d+\(D\)->(\w+)$", d[1].strip())
            if m:
                defs[d[0]] = f"{m.group(1)}->{m.group(2)}"
    before = [(line, d) for line, kind, d in f.stmts if kind == "cond" and line and line < call_line]
    if not before:
        return None
    nearest = max(line for line, _ in before)
    for line, d in before:
        if line != nearest:
            continue
        for v, field in defs.items():
            if re.search(rf"(?<![\w.]){re.escape(v)}(?![\w.])", d):
                return field
    return None


# ---------------------------------------------------------------- step 3
def stage_verdict(procs, prop):
    ps = [p for p in procs if p["property"] == prop]
    checked = [p for p in ps if p["reaches_condition"] and not p["gate"]]
    gated = [p for p in ps if p["reaches_condition"] and p["gate"]]
    if not checked:
        v = "missing" if not gated else "client-gated"
    elif not any(p["proper"] for p in checked):
        v = "improper"
    else:
        v = "ok"
    return v, sorted({f"{p['caller']} -> {p['key_function']}" + (f" [if {p['gate']}]" if p["gate"] else "")
                      for p in checked + gated})


def kconfig(build):
    vals = {}
    for line in open(os.path.join(build, "zephyr/.config")):
        m = re.match(r"CONFIG_(\w+)=(.*)$", line.strip())
        if m:
            vals[m.group(1)] = m.group(2).strip('"')
    return vals


def mode_of(kc, agent):
    if agent:
        for k in ("SWAP_SCRATCH", "SWAP_USING_OFFSET", "SWAP_USING_MOVE", "SWAP_WITHOUT_SCRATCH",
                  "OVERWRITE_ONLY", "DIRECT_XIP_WITH_REVERT", "DIRECT_XIP", "RAM_LOAD_WITH_REVERT",
                  "RAM_LOAD", "SINGLE_APP"):
            if kc.get(f"MCUBOOT_BOOTLOADER_MODE_{k}") == "y":
                return {"SWAP_WITHOUT_SCRATCH": "SWAP_USING_MOVE"}.get(k, k)
        return "?"
    if kc.get("BOOT_UPGRADE_ONLY") == "y":
        return "OVERWRITE_ONLY"
    if kc.get("BOOT_DIRECT_XIP") == "y":
        return "DIRECT_XIP_WITH_REVERT" if kc.get("BOOT_DIRECT_XIP_REVERT") == "y" else "DIRECT_XIP"
    if kc.get("BOOT_RAM_LOAD") == "y":
        return "RAM_LOAD_WITH_REVERT" if kc.get("BOOT_RAM_LOAD_REVERT") == "y" else "RAM_LOAD"
    for k, v in (("BOOT_SWAP_USING_SCRATCH", "SWAP_SCRATCH"), ("BOOT_SWAP_USING_OFFSET", "SWAP_USING_OFFSET"),
                 ("BOOT_SWAP_USING_MOVE", "SWAP_USING_MOVE")):
        if kc.get(k) == "y":
            return v
    return "?"


def boot_extras(boot_build, boot, boot_procs, on_path):
    """P5 / P6 / slot0 re-validation on the boot program, as in chkup_analyze.py."""
    tlv_names = ca.tlv_constants(os.environ.get("MCUBOOT", os.path.join(WS, "mcuboot-mldsa")))
    callers = ca.callers_index(boot.funcs)
    tlv_reads, is_prot = [], []
    for f in boot.funcs.values():
        fname = ca.canon(f.name)
        if fname not in on_path:
            continue
        for line, kind, d in f.stmts:
            if kind == "call" and d[1] == "bootutil_tlv_iter_begin" and len(d[2]) >= 5:
                t, p = d[2][3], d[2][4]
                tlv_reads.append({"func": fname, "line": line,
                                  "type": tlv_names.get(int(t), t) if t.isdigit() else t,
                                  "protected_only": p == "1" if p in ("0", "1") else p})
            if kind == "call" and d[1] == "bootutil_tlv_iter_is_prot" and d[0]:
                first, _ = ca.follow(boot.funcs, callers, f, {d[0]}, set(), set(), max_depth=0)
                is_prot.append({"func": fname, "line": line, "checked": first is not None})
    bad = [t for t in tlv_reads if t["type"] != "IMAGE_TLV_ANY" and t["protected_only"] is not True
           and t["type"] != "IMAGE_TLV_SIG_PURE" and not str(t["type"]).startswith("IMAGE_TLV_ENC")]
    guarded = {i["func"] for i in is_prot if i["checked"]}
    unguarded = [t for t in tlv_reads if t["type"] == "IMAGE_TLV_ANY" and t["protected_only"] is not True
                 and t["func"] not in guarded]
    p5 = "ok" if not bad and not unguarded else \
        "improper (unprotected TLVs not restricted: " + ", ".join(sorted({t["func"] for t in bad + unguarded})) + ")"
    fr = [p for p in boot_procs if p["property"] == "freshness" and p["reaches_condition"]]
    strict, srcs = set(), []
    for p in fr:
        if p["key_function"] == "boot_compare_version":
            srcs.append("image header ih_ver (signed)")
        elif p["key_function"] == "bootutil_get_img_security_cnt":
            prot = [t for t in tlv_reads if t["type"] == "IMAGE_TLV_SEC_CNT"]
            srcs.append("SEC_CNT TLV, protected area only" if prot and all(t["protected_only"] is True for t in prot)
                        else "SEC_CNT TLV, NOT restricted to the protected area")
        elif p["key_function"] == "boot_nv_security_counter_get":
            srcs.append("NV counter (storage partition, nv_counter_flash.c)")
        if p["key_function"] in ("bootutil_get_img_security_cnt", "boot_nv_security_counter_get"):
            for h in p["hops"]:
                for c in h["conds"]:
                    m = re.search(r"if \((\S+) (<|>|<=|>=) (\S+)\)", c)
                    if m and ca.SSA.fullmatch(m.group(1)) and ca.SSA.fullmatch(m.group(3)) and m.group(2) in "<>":
                        strict.add(f"{h['func']}:{c}")
    if not fr:
        p6 = "n/a (no freshness check)"
    elif any("NOT" in s for s in srcs):
        p6 = "improper (rollback value read from unprotected data)"
    elif strict:
        p6 = "improper (equal security counter accepted: older image with the same counter installs)"
    else:
        p6 = "ok"
    # boot_validate_slot(state, slot, bs, expected_swap_type): with all 4 arguments the slot is
    # the 2nd (swap-offset keeps expected_swap_type, whose literal 0 is not a slot); clones that
    # dropped parameters keep only the slot literal, if any
    # read the slot by the callee's own parameter list: GCC clones (.constprop / .isra) drop
    # parameters, and a constant-propagated slot then lives in the clone's "# DEBUG slot => N"
    clones = {}
    for f in boot.funcs.values():
        if ca.canon(f.name) == "boot_validate_slot":
            clones[f.name] = f
            clones.setdefault(f.name.rsplit(".", 1)[0], f)  # call sites print foo.constprop

    def slot_arg(callee, args):
        f = clones.get(callee)
        if f is None:
            return args[1] if len(args) > 1 and args[1].isdigit() else "?"
        if "slot" in f.params:
            i = f.params.index("slot")
            return args[i] if i < len(args) and args[i].isdigit() else "?"
        return f.consts.get("slot", "?")
    vs = sorted({slot_arg(d[1], d[2])
                 for f in boot.funcs.values() if ca.canon(f.name) in on_path
                 for line, kind, d in f.stmts if kind == "call" and ca.canon(d[1]) == "boot_validate_slot"})
    vs_const = next((f.consts["slot"] for f in boot.funcs.values() if ca.canon(f.name) == "boot_validate_slot"
                     and ".constprop" in f.name and "slot" in f.consts), None)
    if vs_const:
        vs = sorted(set(x if x != "?" else vs_const for x in vs))
    return {"P5": p5, "P6": p6, "P6_sources": sorted(set(srcs)), "P6_strict": sorted(strict),
            "tlv_reads": tlv_reads, "is_prot": is_prot, "validated_slots": vs}


def chain_verdicts(agent_procs, boot_procs, extras, kc_a, kc_b):
    out = {}
    fixed_slots = mode_of(kc_b, False) not in ("DIRECT_XIP", "DIRECT_XIP_WITH_REVERT", "RAM_LOAD",
                                               "RAM_LOAD_WITH_REVERT")
    for prop in PROPERTIES:
        av, aproc = stage_verdict(agent_procs, prop)
        bv, bproc = stage_verdict(boot_procs, prop)
        if bv == "ok":
            v = "ok"
            if prop in ("authenticity", "integrity") and fixed_slots and "0" not in extras["validated_slots"]:
                v = "partial (upgrade only; primary slot not re-validated at boot)"
        elif av == "ok":
            v = "improper (agent pre-check only: unauthenticated data before the reset; " \
                "the bootloader does not check)"
        elif av == "client-gated":
            v = "improper (only the agent checks, and only if the client asks)"
        elif bv == "improper" or av == "improper":
            v = "improper"
        else:
            v = "missing"
        out[prop] = {"verdict": v, "agent": av, "boot": bv, "agent_procedures": aproc, "boot_procedures": bproc}
    out["P5_unsigned_field_use"] = {"verdict": extras["P5"]}
    p6 = extras["P6"]
    if p6.startswith("improper (equal") and out["freshness"]["agent"] == "ok":
        p6 = "partial (bootloader accepts an equal counter; the agent rejects versions that are not " \
             "newer, but only on the update channel)"
    out["P6_rollback_value_protection"] = {"verdict": p6, "sources": extras["P6_sources"],
                                           "strict_counter_compare": extras["P6_strict"]}
    gated_p = [p for p in agent_procs if p["gate"] and p["reaches_condition"]]
    gated = sorted({f"{p['caller']} -> {p['key_function']} [if {p['gate']}]" for p in gated_p})
    uncovered = [p for p in gated_p if out.get(p["property"], {}).get("agent") != "ok"]
    if uncovered:
        p7 = "improper (a check runs only when a request field asks for it)"
    elif gated:
        p7 = "ok (client-gated check present, an unconditional agent check covers the property)"
    else:
        p7 = "ok"
    out["P7_client_gated_check"] = {"verdict": p7, "checks": gated}
    ma, mb = mode_of(kc_a, True), mode_of(kc_b, False)
    p8 = []
    if ma != mb:
        p8.append(f"update mode: agent {ma} vs bootloader {mb}")
    if kc_a.get("MCUMGR_GRP_IMG_ALLOW_CONFIRM_NON_ACTIVE_IMAGE_SECONDARY") == "y":
        p8.append("agent can confirm slot1 without a test boot (no revert)")
    if kc_a.get("MCUMGR_GRP_IMG_ALLOW_ERASE_PENDING") == "y":
        p8.append("agent can erase a pending slot")
    if mb == "OVERWRITE_ONLY":
        p8.append("bootloader cannot revert a failed update (overwrite-only: a test image is final)")
    out["P8_agent_boot_consistency"] = {"verdict": "improper (" + "; ".join(p8) + ")" if p8 else "ok",
                                        "agent_mode": ma, "boot_mode": mb}
    return out


SHORT = {"P5_unsigned_field_use": "P5", "P6_rollback_value_protection": "P6",
         "P7_client_gated_check": "P7", "P8_agent_boot_consistency": "P8"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("agent_build")
    ap.add_argument("boot_build")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    agent, boot = Program("agent", a.agent_build), Program("boot", a.boot_build)

    entries, phases, ufg_edges, complete, _ = recover(agent, boot)
    self_confirm = phases.pop("_self_confirm")
    on_agent = set().union(*[set(p["chains"]) for k, p in phases.items() if p["program"] == "agent"])
    on_upgrade = set().union(*[set(phases[k]["chains"]) for k in phases
                               if k in ("agent:upload", "agent:mark", "agent:reset")])
    on_boot = set(phases["boot"]["chains"])
    corpus_b = dict(ca.CORPUS, **CORPUS_EXTRA_BOOT)
    agent_procs = key_calls(agent, on_upgrade, dict(ca.CORPUS, **AGENT_CORPUS))
    boot_procs = key_calls(boot, on_boot, corpus_b)
    extras = boot_extras(a.boot_build, boot, boot_procs, on_boot)
    kc_a, kc_b = kconfig(a.agent_build), kconfig(a.boot_build)
    verdict = chain_verdicts(agent_procs, boot_procs, extras, kc_a, kc_b)
    alerts = []
    for k, v in verdict.items():
        kind = v["verdict"].split()[0]
        if kind in ("missing", "improper", "partial"):
            alerts.append({"property": SHORT.get(k, k), "kind": kind, "detail": v["verdict"]})

    os.makedirs(a.out, exist_ok=True)
    json.dump({"entries": entries, "ufg_edges": ufg_edges, "ufg_complete": complete,
               "phases": {k: {"program": v["program"], "entry": v["entry"], "functions": sorted(v["chains"])}
                          for k, v in phases.items()},
               "indirect_edges": {"agent": {k: sorted(x[0] for x in v) for k, v in agent.indirect_edges.items()
                                            if k in on_agent}}},
              open(os.path.join(a.out, "ufg.json"), "w"), indent=1)
    md = ["# UFG (update flow graph) — agent + MCUboot", "",
          f"agent: {a.agent_build}", f"boot: {a.boot_build}", "", "## Entry finder", "",
          "| phase | entry | candidates (score) |", "|---|---|---|"]
    md += [f"| {ph} | {e['entry']} | {', '.join(f'{n}({s})' for s, n in e['candidates'])} |"
           for ph, e in entries.items()]
    md += ["", "## Program edges", "", "| from | to | kind | via |", "|---|---|---|---|"]
    md += [f"| {e['from']} | {e['to']} | {e['kind']} | {', '.join(e['via']) or 'NOT FOUND'} |" for e in ufg_edges]
    md += ["", f"UFG complete: {complete}", f"new image confirms itself: {self_confirm}", ""]
    for k, p in phases.items():
        md += [f"## {k} (entry {p['entry']}, {len(p['chains'])} functions)", "", "```"] + p["tree"][:400] + ["```", ""]
    open(os.path.join(a.out, "ufg.md"), "w").write("\n".join(md) + "\n")

    with open(os.path.join(a.out, "procedures.tsv"), "w") as fo:
        fo.write("stage\tproperty\tkey_function\tproper\tcaller\tline\treaches_condition\tgate\tfirst_condition\n")
        for st, ps in (("agent", agent_procs), ("boot", boot_procs)):
            for p in sorted(ps, key=lambda p: (p["property"], p["caller"], p["line"])):
                fo.write("\t".join(str(x) for x in (st, p["property"], p["key_function"], p["proper"], p["caller"],
                                                     p["line"], p["reaches_condition"], p["gate"] or "",
                                                     p["first_condition"])) + "\n")
    kc_keys_b = ["BOOT_VALIDATE_SLOT0", "MCUBOOT_DOWNGRADE_PREVENTION", "MCUBOOT_DOWNGRADE_PREVENTION_SECURITY_COUNTER",
                 "MCUBOOT_HW_DOWNGRADE_PREVENTION", "MCUBOOT_USE_TLV_ALLOW_LIST", "MCUBOOT_UUID_VID",
                 "MCUBOOT_UUID_CID", "BOOT_ENCRYPT_IMAGE", "BOOT_UPGRADE_ONLY", "MCUBOOT_CHECK_HEADER_LOAD_ADDRESS"]
    kc_keys_a = ["APP_UPLOAD_PRECHECK", "IMG_ENABLE_IMAGE_CHECK", "MCUMGR_GRP_IMG_ALLOW_CONFIRM_NON_ACTIVE_IMAGE_SECONDARY",
                 "MCUMGR_GRP_IMG_ALLOW_ERASE_PENDING"]
    json.dump({"kconfig_boot": {k: kc_b.get(k, "n") for k in kc_keys_b},
               "kconfig_agent": {k: kc_a.get(k, "n") for k in kc_keys_a},
               "verdict": verdict, "alerts": alerts, "agent_procedures": agent_procs, "boot_procedures": boot_procs,
               "tlv_reads": extras["tlv_reads"], "validated_slots": extras["validated_slots"],
               "ufg_complete": complete, "self_confirm": self_confirm},
              open(os.path.join(a.out, "verdict.json"), "w"), indent=1)
    lines = [f"# ChkUp full-chain verdict — {os.path.basename(a.agent_build)} + {os.path.basename(a.boot_build)}", "",
             "| property | chain verdict | agent stage | boot stage | procedures |", "|---|---|---|---|---|"]
    for k, v in verdict.items():
        procs = "; ".join(v.get("agent_procedures", []) + v.get("boot_procedures", [])) or \
            "; ".join(v.get("checks", []) or v.get("sources", [])) or "-"
        lines.append(f"| {k} | {v['verdict']} | {v.get('agent', '-')} | {v.get('boot', '-')} | {procs} |")
    lines += ["", "## Alerts", ""] + [f"- {x['property']}: {x['detail']}" for x in alerts]
    open(os.path.join(a.out, "verdict.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
