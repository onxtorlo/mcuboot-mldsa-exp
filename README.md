# mcuboot-mldsa-exp

Replacing the MCUboot image signature with ML-DSA on STM32F429I-DISC1.
This repo is the west manifest plus everything that is not MCUboot source
(app, board config, scripts, results). MCUboot changes live in the fork
[onxtorlo/mcuboot](https://github.com/onxtorlo/mcuboot), branch `sign-replace`.

| Component | Version |
|---|---|
| Zephyr | v4.4.2 |
| MCUboot | v2.4.0 (fork, `sign-replace`) |
| Zephyr SDK | 1.0.1 (`arm-zephyr-eabi`) |
| Python `cryptography` | 50.0.1 |
| OpenOCD | 0.12.0 |

## Workspace setup (WSL, once per PC)

```bash
west init -m https://github.com/onxtorlo/mcuboot-mldsa-exp ~/secureboot
cd ~/secureboot
python3 -m venv .venv && . .venv/bin/activate
pip install -U pip west
west update --narrow -o=--depth=1
pip install -r zephyr/scripts/requirements.txt
pip install -r bootloader/mcuboot/scripts/requirements.txt
pip install -U "cryptography>=50"
west zephyr-export
west sdk install --version 1.0.1 -t arm-zephyr-eabi

# MCUboot fork: full history + push remote + work branch
cd bootloader/mcuboot
git fetch --unshallow
git remote add origin git@github.com:onxtorlo/mcuboot.git
git fetch origin sign-replace && git checkout -B sign-replace origin/sign-replace
```

After `west update`, run `git checkout <branch>` again in `bootloader/mcuboot`
(west leaves it on a detached HEAD).

Signing keys are not committed. Generate one per PC:

```bash
python bootloader/mcuboot/scripts/imgtool.py keygen -k mcuboot-mldsa-exp/keys/rsa2048.pem -t rsa-2048
```

## Board

Attach the ST-Link to WSL (PowerShell): `usbipd attach --wsl --busid <busid>`.
Serial console: `minicom -D /dev/ttyACM0 -b 115200` (one reader at a time).

Flash layout (`boot_conf/stm32f429i_disc1.overlay`):

| Partition | Address | Size |
|---|---|---|
| mcuboot | 0x08000000 | 128 KB |
| slot0 | 0x08020000 | 768 KB |
| scratch | 0x080E0000 | 128 KB |
| storage | 0x08100000 | 128 KB |
| slot1 | 0x08120000 | 768 KB |

## Boot flow (run from `~/secureboot`)

```bash
S=mcuboot-mldsa-exp/scripts
$S/build_boot.sh rsa2048              # MCUboot with boot_conf/rsa2048.conf + keys/rsa2048.pem
$S/build_app.sh v1                    # apps/hello, prints "[v1] Hello World!"
$S/sign_app.sh rsa2048 v1 1.0.0
$S/flash.sh erase
$S/flash.sh boot rsa2048
$S/flash.sh slot0 build/hello_v1/hello_v1_rsa2048.bin

# Upgrade: v2 into slot1, swapped in on next boot
$S/build_app.sh v2
$S/sign_app.sh rsa2048 v2 2.0.0 upgrade
$S/flash.sh slot1 build/hello_v2/hello_v2_rsa2048_upgrade.bin

# Images that must be rejected (bad payload / bad signature / wrong key)
$S/make_bad_images.sh rsa2048 v1
```

`west flash` defaults to STM32CubeProgrammer; the scripts use `--runner openocd`.

## Measurement

`CONFIG_BOOT_MEASURE_TIMING` (added in the MCUboot fork) counts CPU cycles with
the Cortex-M DWT counter and prints `MEAS` lines once `boot_go()` returns:

| Stage | Covers |
|---|---|
| `total` | bootloader `main()` entry until `boot_go()` returns (includes log output) |
| `validate` | `bootutil_img_validate()` |
| `hash` | `bootutil_img_hash()` (SHA-256 over header + payload) |
| `sig` | `bootutil_verify_sig()` |
| `result` | last validation: `ok`, `hash_mismatch`, `no_key`, `bad_sig`, `other` |

With the option off the bootloader is byte-identical to the unmodified build.

```bash
$S/build_boot.sh rsa2048 measure       # boot_conf/rsa2048.conf + boot_conf/measure.conf
$S/flash.sh boot rsa2048_measure
python $S/capture_boot.py              # resets the board, prints the log and parsed values
python $S/capture_boot.py --csv mcuboot-mldsa-exp/results/rsa2048.csv --label rsa2048
```

`capture_boot.py` needs the serial port to itself (close minicom first).

A full measurement run (N valid boots + 3 rejection cases, board restored at the
end) saves everything in one directory under `results/`:

```bash
$S/build_boot.sh rsa2048 measure && $S/build_boot.sh rsa2048
$S/measure_boot.sh rsa2048 rsa2048_measure 10 mcuboot-mldsa-exp/results/<date>_<name> rsa2048
```

| File | Content |
|---|---|
| `summary.md` | tables for slides: environment, image layout, timing stats, rejections, sizes |
| `notes.md` | how to read the run, known issues (written by hand) |
| `meta.json` | versions, git commits, signed image TLV layout |
| `boot_ok.csv` / `reject.csv` | one row per boot, cycles per stage |
| `build_size.csv` | bootloader text/data/bss, FLASH/RAM |
| `logs/*.log` | raw serial log of every boot |
| `build_logs/*.log` | west build output of each bootloader |

## Checks done (RSA-2048)

| Case | Result |
|---|---|
| Signed v1 in slot0 | boots `[v1]` |
| Signed v2 in slot1 (upgrade) | swap-using-scratch, boots `[v2]` |
| 1 bit flipped in code | rejected, `result=hash_mismatch` |
| 1 bit flipped in signature | rejected, `result=bad_sig` |
| Signed with another key | rejected, `result=no_key` |

## ChkUp: update-verification checker (run from `~/secureboot`)

ChkUp (Wu et al., USENIX Security 2024) adapted to MCUboot: for each Kconfig variant it
recovers the boot/update path, finds the verification procedures, judges authenticity /
integrity / freshness / compatibility (+ P5 unsigned-field use, P6 rollback value), and
validates every alert on the board with a PoC image.

```bash
S=mcuboot-mldsa-exp/scripts
# static only (steps 1-3), default variants: base dgp dgp_seccnt hwdgp noval0 noallow
$S/chkup.sh mldsa65 mcuboot-mldsa-exp/results/<date>_chkup
# + board validation of the alerts, + PoCs for properties without an alert (false negatives)
$S/chkup.sh mldsa65 mcuboot-mldsa-exp/results/<date>_chkup --board --negative base dgp overwrite+dgp
```

| step | script | what |
|---|---|---|
| 1 | `callgraph_paths.py` | call graph of an analysis build (`boot_conf/callgraph.conf`), `main` -> `do_boot` |
| 2-3 | `chkup_analyze.py` | key functions (corpus), result/out-buffer -> condition on GIMPLE SSA, verdicts + alerts |
| 4 | `chkup_validate.py`, `chkup_images.py` | PoC per alert (ChkUp Table 2); attack image runs = TP, rejected = FP |
| all | `chkup.sh`, `chkup_report.py` | build variants, run steps, `report.md` |
| step 4 again | `chkup_revalidate.sh <outdir> <conf> <build>...` | re-run board PoCs of an existing run with the current validator, rewrite `report.md` |

Variants are `boot_conf/chkup_<name>.conf`; `a+b` combines fragments. The board run needs the
ST-Link attached to WSL (`usbipd attach --wsl --busid 1-4 --auto-attach` on Windows keeps it).

## ChkUp over the full update chain (update agent + MCUboot)

The board runs a FOTA application (`apps/fota`) that is the update agent: MCUmgr SMP over
the console UART (USART1 / ST-Link VCP). An update is upload (img_mgmt writes slot1) ->
image state "test" (slot1 trailer) -> reset -> MCUboot validates, decrypts, swaps -> the new
image confirms itself after a self test (otherwise MCUboot reverts at the next reset).

Board default build = every security option that is off by default, on:

| where | fragment | options |
|---|---|---|
| MCUboot | `boot_conf/secure_all.conf` | UUID VID/CID, header load address check, encrypted images (+ encrypted key TLV in the swap trailer), FIH profile HIGH, RAM cleanup, measured boot + shared boot info (retention), stack canaries (all), HW stack protection |
| MCUboot | `boot_conf/secure_hwdgp.conf` | HW downgrade prevention + counter-limited + lock (NV counter in the storage partition) |
| both | `boot_conf/secure.overlay` | STM32 TRNG on, 1 KB retained RAM for MCUboot -> app data |
| agent | `apps/fota/secure.conf` | upload pre-check hook (version / counter / UUID / load address / size), image hash check, status hooks, img_mgmt mutex, too-large check (bootloader info), no permanent confirm of slot1, no erase of a pending slot |

Image encryption uses the key type of the signature: RSA-OAEP / ECIES-P256 / ECIES-X25519,
and ML-KEM-768 (ML-DSA-44/65) or ML-KEM-1024 (ML-DSA-87) added in the MCUboot fork
(`keys/enc_*.pem`, `# ENC=` / `# AES=` in `boot_conf/<sig>.conf`). The MCUboot changes are on
the fork branch `chkup-fullchain` (work tree `~/secureboot/mcuboot-mldsa`); a Zephyr build fix
is in `patches/zephyr_img_mgmt_blinfo.diff`; mlkem-native is pinned in `west.yml`.

```bash
S=mcuboot-mldsa-exp/scripts
$S/build_boot.sh mldsa65 secure_all secure_hwdgp
$S/build_fota.sh v2 secure && $S/build_fota.sh v3 secure
$S/sign_fota.sh mldsa65 fota_v2_secure 2.0.0 5 build/v2.bin          # slot0 (never encrypted)
$S/sign_fota.sh mldsa65 fota_v3_secure 3.0.0 6 build/v3.bin enc      # upgrade
$S/flash.sh erase && $S/flash.sh boot mldsa65_secure_all_secure_hwdgp && $S/flash.sh slot0 build/v2.bin
python $S/fota_update.py build/v3.bin --before-tag v2 --reboots 2    # SMP upload, test, reset, capture
```

ChkUp on the chain (steps 1-4 per variant, then the stripped-image recognition and report):

| step | script | what |
|---|---|---|
| 1-3 | `chkup_chain.py` | UFG over agent + MCUboot (handler-table entry finder, function-pointer resolution, trailer / reset / jump edges), key calls -> conditions per stage, chain verdicts, P5-P8 |
| 2 (binary) | `chkup_binrecog.py`, `chkup_chain_binrecog.sh` | stripped images: ChkUp features + relative distance, top 5, VEX DFG isomorphism; scored against symbols |
| 4 | `chkup_chain_validate.py`, `fota_update.py` | PoCs through the agent (SMP) and around it (slot1 + trailer written directly) |
| all | `chkup_chain.sh`, `chkup_chain_all.sh`, `chkup_chain_report.py` | variants (`full`, `stock`, `nodgp`, `swdgp`, `nouuid`, `noprecheck`, ... in `chkup_chain.sh`), report |

```bash
$S/chkup_chain.sh mldsa65 mcuboot-mldsa-exp/results/<date>_chkup_chain --board --negative full stock
$S/chkup_chain_all.sh mcuboot-mldsa-exp/results/<date>_chkup_fullchain   # every configuration
```
