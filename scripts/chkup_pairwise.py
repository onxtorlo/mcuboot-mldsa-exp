#!/usr/bin/env python3
"""Pairwise (2-way covering array) configurations of the update chain for ChkUp.

Twelve factors that change a ChkUp verdict (bootloader + update agent). Every pair of
values of any two factors appears in at least one configuration (allpairspy); the
Kconfig rule "SW downgrade prevention with the security counter needs a swap mode"
is a constraint. The 9 x 4 values of the two widest factors make 36 the minimum.

For each configuration it writes
  boot_conf/chkup_pwNN.conf      MCUboot fragment, applied after secure_all.conf
  boot_conf/chkup_app_pwNN.conf  agent fragment, applied after apps/fota/secure.conf
and pairwise.csv with the factor values, the slot layout and the expected verdict per
property (the oracle the static results are compared with, see expected()).

usage: scripts/chkup_pairwise.py <outdir>     (writes <outdir>/pairwise.csv too)
"""
import csv
import os
import sys

from allpairspy import AllPairs

EXP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FACTORS = [
    ("DGP", ["none", "sw_ver", "sw_ver_build", "sw_cnt", "sw_cnt_build", "hw", "hw_limited", "hw_lock",
             "hw_limited_lock"]),
    ("BOOTMODE", ["swap_scratch", "swap_move", "swap_offset", "overwrite"]),
    ("UUID", ["none", "vid", "cid", "vid_cid"]),
    ("ENC", ["off", "on", "on_enctlv"]),
    ("LOADADDR", ["on", "off"]),
    ("VALIDATE_SLOT0", ["on", "off"]),
    ("TLV_ALLOWLIST", ["on", "off"]),
    ("MEASURED_BOOT", ["on", "off"]),
    ("AGENT_MODE", ["match", "mismatch"]),
    ("PRECHECK", ["on", "off"]),
    ("ALLOW_CONFIRM", ["on", "off"]),
    ("ALLOW_ERASE", ["on", "off"]),
]
NAMES = [n for n, _ in FACTORS]


def valid(row):
    d = dict(zip(NAMES, row))
    return not (d.get("BOOTMODE") == "overwrite" and str(d.get("DGP", "")).startswith("sw_cnt"))


def yn(b):
    return "y" if b else "n"


# agent Kconfig mode for each bootloader mode, and the one a mismatched agent assumes
AGENT_MODE_SYM = {"swap_scratch": "SWAP_SCRATCH", "swap_move": "SWAP_USING_MOVE",
                  "swap_offset": "SWAP_USING_OFFSET", "overwrite": "OVERWRITE_ONLY"}
MISMATCH = {"swap_scratch": "swap_offset",  # Zephyr 4.4's default when nothing says otherwise
            "swap_move": "swap_scratch", "swap_offset": "swap_scratch", "overwrite": "swap_scratch"}
LAYOUT = {"swap_scratch": "default", "overwrite": "default", "swap_move": "move", "swap_offset": "offset"}


def boot_fragment(d):
    dgp = d["DGP"]
    sw, hw = dgp.startswith("sw_"), dgp.startswith("hw")
    lines = [
        f"CONFIG_MCUBOOT_DOWNGRADE_PREVENTION={yn(sw)}" if sw else None,
        f"CONFIG_MCUBOOT_DOWNGRADE_PREVENTION_SECURITY_COUNTER={yn(dgp.startswith('sw_cnt'))}" if sw else None,
        f"CONFIG_BOOT_VERSION_CMP_USE_BUILD_NUMBER={yn(dgp.endswith('_build'))}" if sw else None,
        "CONFIG_MCUBOOT_HW_DOWNGRADE_PREVENTION=y" if hw else None,
        f"CONFIG_MCUBOOT_HW_DOWNGRADE_PREVENTION_COUNTER_LIMITED={yn('limited' in dgp)}" if hw else None,
        f"CONFIG_MCUBOOT_HW_DOWNGRADE_PREVENTION_LOCK={yn('lock' in dgp)}" if hw else None,
        "CONFIG_BOOT_NV_COUNTER_FLASH=y" if hw else None,
        {"swap_scratch": None, "swap_move": "CONFIG_BOOT_SWAP_USING_MOVE=y",
         "swap_offset": "CONFIG_BOOT_SWAP_USING_OFFSET=y", "overwrite": "CONFIG_BOOT_UPGRADE_ONLY=y"}[d["BOOTMODE"]],
        f"CONFIG_MCUBOOT_UUID_VID={yn(d['UUID'] in ('vid', 'vid_cid'))}",
        f"CONFIG_MCUBOOT_UUID_CID={yn(d['UUID'] in ('cid', 'vid_cid'))}",
        f"CONFIG_BOOT_ENCRYPT_IMAGE={yn(d['ENC'] != 'off')}",
        f"CONFIG_BOOT_SWAP_SAVE_ENCTLV={yn(d['ENC'] == 'on_enctlv')}" if d["ENC"] != "off" else None,
        f"CONFIG_MCUBOOT_CHECK_HEADER_LOAD_ADDRESS={yn(d['LOADADDR'] == 'on')}",
        f"CONFIG_BOOT_VALIDATE_SLOT0={yn(d['VALIDATE_SLOT0'] == 'on')}",
        f"CONFIG_MCUBOOT_USE_TLV_ALLOW_LIST={yn(d['TLV_ALLOWLIST'] == 'on')}",
        f"CONFIG_MEASURED_BOOT={yn(d['MEASURED_BOOT'] == 'on')}",
    ]
    return [x for x in lines if x]


def agent_mode(d):
    return d["BOOTMODE"] if d["AGENT_MODE"] == "match" else MISMATCH[d["BOOTMODE"]]


def agent_fragment(d):
    return [f"CONFIG_MCUBOOT_BOOTLOADER_MODE_{AGENT_MODE_SYM[agent_mode(d)]}=y",
            f"CONFIG_APP_UPLOAD_PRECHECK={yn(d['PRECHECK'] == 'on')}",
            f"CONFIG_MCUMGR_GRP_IMG_ALLOW_CONFIRM_NON_ACTIVE_IMAGE_SECONDARY={yn(d['ALLOW_CONFIRM'] == 'on')}",
            f"CONFIG_MCUMGR_GRP_IMG_ALLOW_ERASE_PENDING={yn(d['ALLOW_ERASE'] == 'on')}"]


def expected(d):
    """Verdict the configuration should get, from what is switched on (first word only).
    authenticity / integrity: the signature always runs; partial without slot0 re-validation.
    freshness: ok with any bootloader downgrade prevention; else improper (the agent's own
      img_mgmt check depends on the client flag; the pre-check, when on, is agent-only).
    compatibility: ok with any UUID check in the bootloader; improper if only the agent
      pre-check compares UUIDs; missing otherwise. (The load-address check is an inline
      comparison, not a key call: ChkUp's rule does not see it - expected to stay out.)
    P5: improper if the TLV allow list is off or measured boot reads unprotected TLVs.
    P6: n/a without downgrade prevention; ok for the version compare; a security counter
      compare accepts an equal value: partial when the agent pre-check rejects older
      versions, improper otherwise.
    P7: improper when nothing unconditional in the agent covers freshness (pre-check off).
    P8: improper on an agent / bootloader mode mismatch, an allow option, or overwrite-only.
    """
    dgp = d["DGP"]
    pre = d["PRECHECK"] == "on"
    fresh = "ok" if dgp != "none" else "improper"
    if d["UUID"] != "none":
        compat = "ok"
    else:
        compat = "improper" if pre else "missing"
    p5 = "improper" if d["TLV_ALLOWLIST"] == "off" or d["MEASURED_BOOT"] == "on" else "ok"
    if dgp == "none":
        p6 = "n/a"
    elif dgp.startswith("sw_ver"):
        p6 = "ok"
    else:
        p6 = "partial" if pre else "improper"
    p8 = "improper" if (d["AGENT_MODE"] == "mismatch" or d["ALLOW_CONFIRM"] == "on" or
                        d["ALLOW_ERASE"] == "on" or d["BOOTMODE"] == "overwrite") else "ok"
    auth = "ok" if d["VALIDATE_SLOT0"] == "on" else "partial"
    return {"authenticity": auth, "integrity": auth, "freshness": fresh, "compatibility": compat,
            "P5_unsigned_field_use": p5, "P6_rollback_value_protection": p6,
            "P7_client_gated_check": "ok" if pre else "improper", "P8_agent_boot_consistency": p8}


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    rows = list(AllPairs([v for _, v in FACTORS], filter_func=valid))
    recs = []
    for i, row in enumerate(rows, 1):
        d = dict(zip(NAMES, row))
        name = f"pw{i:02d}"
        hdr = f"# ChkUp pairwise configuration {name} (scripts/chkup_pairwise.py): " + \
              ", ".join(f"{k}={v}" for k, v in d.items())
        with open(os.path.join(EXP, "boot_conf", f"chkup_{name}.conf"), "w") as f:
            f.write(hdr + "\n# MCUboot, applied after boot_conf/secure_all.conf\n" + "\n".join(boot_fragment(d)) + "\n")
        with open(os.path.join(EXP, "boot_conf", f"chkup_app_{name}.conf"), "w") as f:
            f.write(hdr + "\n# update agent, applied after apps/fota/secure.conf\n" + "\n".join(agent_fragment(d)) + "\n")
        exp = expected(d)
        recs.append({"config": name, **d, "agent_mode_kconfig": agent_mode(d), "layout": LAYOUT[d["BOOTMODE"]],
                     **{f"expect_{k}": v for k, v in exp.items()}})
    with open(os.path.join(out, "pairwise.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(recs[0]))
        w.writeheader()
        w.writerows(recs)
    print(f"{len(recs)} configurations -> boot_conf/chkup_pw*.conf, chkup_app_pw*.conf, {out}/pairwise.csv")


if __name__ == "__main__":
    main()
