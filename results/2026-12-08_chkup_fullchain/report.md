# ChkUp over the full update chain — 2026-12-08

## mldsa65

### Static verdicts (steps 1-3)

| variant | UFG | auth | integ | fresh | compat | P5 | P6 | P7 | P8 | alerts |
|---|---|---|---|---|---|---|---|---|---|---|
| full | ok | ok | ok | ok | ok | **improper** | **partial** | ok | ok | 2 |
| stock | ok | ok | ok | **improper** | **missing** | ok | **n/a** | **improper** | **improper** | 4 |
| nodgp | ok | ok | ok | **improper** | ok | **improper** | **n/a** | ok | ok | 2 |
| swdgp | ok | ok | ok | ok | ok | **improper** | **partial** | ok | ok | 2 |
| nouuid | ok | ok | ok | ok | **improper** | **improper** | **partial** | ok | ok | 3 |
| noprecheck | ok | ok | ok | ok | ok | **improper** | **improper** | **improper** | ok | 3 |
| nouuid_noprecheck | ok | ok | ok | ok | **missing** | **improper** | **improper** | **improper** | ok | 4 |
| nodgp_noprecheck | ok | ok | ok | **improper** | ok | **improper** | **n/a** | **improper** | ok | 3 |
| noenc | ok | ok | ok | ok | ok | **improper** | **partial** | ok | ok | 2 |
| noval0 | ok | **partial** | **partial** | ok | ok | **improper** | **partial** | ok | ok | 4 |
| noallow | ok | ok | ok | ok | ok | **improper** | **partial** | ok | ok | 2 |
| allowperm | ok | ok | ok | ok | ok | **improper** | **partial** | ok | **improper** | 3 |
| overwrite | ok | ok | ok | ok | ok | **improper** | **partial** | ok | **improper** | 3 |
| modemismatch | ok | ok | ok | ok | ok | **improper** | **partial** | ok | **improper** | 3 |

### Board validation (step 4)

| variant | baseline | alerts | TP | FP | negative | TN | FN |
|---|---|---|---|---|---|---|---|
| full | ok | 2 | 1 | 1 | 14 | 14 | 0 |
| stock | ok | 4 | 4 | 0 | 7 | 7 | 0 |
| nodgp | ok | 2 | 1 | 1 | 11 | 11 | 0 |
| swdgp | ok | 2 | 1 | 1 | 14 | 14 | 0 |
| nouuid | ok | 3 | 2 | 1 | 10 | 10 | 0 |
| noprecheck | ok | 3 | 2 | 1 | 14 | 14 | 0 |
| nouuid_noprecheck | ok | 4 | 3 | 1 | 10 | 10 | 0 |
| nodgp_noprecheck | ok | 3 | 2 | 1 | 11 | 11 | 0 |
| noenc | ok | 2 | 1 | 1 | 13 | 13 | 0 |
| noval0 | ok | 4 | 3 | 1 | 9 | 9 | 0 |
| noallow | ok | 2 | 2 | 0 | 14 | 14 | 0 |
| allowperm | ok | 3 | 2 | 1 | 13 | 13 | 0 |
| overwrite | ok | 3 | 2 | 1 | 13 | 13 | 0 |
| modemismatch | ENV-FAIL | 3 | 2 | 1 | 13 | 13 | 0 |

### Stripped-image recognition (hybrid step 2)

| setting | functions | top-1 (features) | top-5 | DFG-confirmed correct | DFG wrong |
|---|---|---|---|---|---|
| agent_default | 9 | 4 | 6 | 0 | 0 |
| agent_sameconf | 12 | 12 | 12 | 12 | 0 |
| boot_default | 12 | 5 | 7 | 0 | 0 |
| boot_sameconf | 18 | 17 | 18 | 17 | 1 |

## mldsa44

### Static verdicts (steps 1-3)

| variant | UFG | auth | integ | fresh | compat | P5 | P6 | P7 | P8 | alerts |
|---|---|---|---|---|---|---|---|---|---|---|
| full | ok | ok | ok | ok | ok | **improper** | **partial** | ok | ok | 2 |
| stock | ok | ok | ok | **improper** | **missing** | ok | **n/a** | **improper** | **improper** | 4 |
| nodgp | ok | ok | ok | **improper** | ok | **improper** | **n/a** | ok | ok | 2 |
| swdgp | ok | ok | ok | ok | ok | **improper** | **partial** | ok | ok | 2 |
| nouuid | ok | ok | ok | ok | **improper** | **improper** | **partial** | ok | ok | 3 |
| noprecheck | ok | ok | ok | ok | ok | **improper** | **improper** | **improper** | ok | 3 |
| nouuid_noprecheck | ok | ok | ok | ok | **missing** | **improper** | **improper** | **improper** | ok | 4 |
| nodgp_noprecheck | ok | ok | ok | **improper** | ok | **improper** | **n/a** | **improper** | ok | 3 |
| noenc | ok | ok | ok | ok | ok | **improper** | **partial** | ok | ok | 2 |
| noval0 | ok | **partial** | **partial** | ok | ok | **improper** | **partial** | ok | ok | 4 |
| noallow | ok | ok | ok | ok | ok | **improper** | **partial** | ok | ok | 2 |
| allowperm | ok | ok | ok | ok | ok | **improper** | **partial** | ok | **improper** | 3 |
| overwrite | ok | ok | ok | ok | ok | **improper** | **partial** | ok | **improper** | 3 |
| modemismatch | ok | ok | ok | ok | ok | **improper** | **partial** | ok | **improper** | 3 |

### Board validation (step 4)

| variant | baseline | alerts | TP | FP | negative | TN | FN |
|---|---|---|---|---|---|---|---|
| full | ok | 2 | 1 | 1 | 0 | 0 | 0 |
| stock | ok | 4 | 4 | 0 | 0 | 0 | 0 |
| nodgp | ok | 2 | 1 | 1 | 0 | 0 | 0 |
| swdgp | ok | 2 | 1 | 1 | 0 | 0 | 0 |
| nouuid | ok | 3 | 2 | 1 | 0 | 0 | 0 |
| noprecheck | ok | 3 | 2 | 1 | 0 | 0 | 0 |
| nouuid_noprecheck | ok | 4 | 3 | 1 | 0 | 0 | 0 |
| nodgp_noprecheck | ok | 3 | 2 | 1 | 0 | 0 | 0 |
| noenc | ok | 2 | 1 | 1 | 0 | 0 | 0 |
| noval0 | ok | 4 | 3 | 1 | 0 | 0 | 0 |
| noallow | ok | 2 | 2 | 0 | 0 | 0 | 0 |
| allowperm | ok | 3 | 2 | 1 | 0 | 0 | 0 |
| overwrite | ok | 3 | 2 | 1 | 0 | 0 | 0 |
| modemismatch | ENV-FAIL | 3 | 2 | 1 | 0 | 0 | 0 |

### Stripped-image recognition (hybrid step 2)

| setting | functions | top-1 (features) | top-5 | DFG-confirmed correct | DFG wrong |
|---|---|---|---|---|---|
| agent_default | 9 | 4 | 6 | 0 | 0 |
| agent_sameconf | 12 | 12 | 12 | 12 | 0 |
| boot_default | 12 | 5 | 7 | 0 | 0 |
| boot_sameconf | 18 | 17 | 18 | 17 | 1 |

## mldsa87

### Static verdicts (steps 1-3)

| variant | UFG | auth | integ | fresh | compat | P5 | P6 | P7 | P8 | alerts |
|---|---|---|---|---|---|---|---|---|---|---|
| full | ok | ok | ok | ok | ok | **improper** | **partial** | ok | ok | 2 |
| stock | ok | ok | ok | **improper** | **missing** | ok | **n/a** | **improper** | **improper** | 4 |
| nodgp | ok | ok | ok | **improper** | ok | **improper** | **n/a** | ok | ok | 2 |
| swdgp | ok | ok | ok | ok | ok | **improper** | **partial** | ok | ok | 2 |
| nouuid | ok | ok | ok | ok | **improper** | **improper** | **partial** | ok | ok | 3 |
| noprecheck | ok | ok | ok | ok | ok | **improper** | **improper** | **improper** | ok | 3 |
| nouuid_noprecheck | ok | ok | ok | ok | **missing** | **improper** | **improper** | **improper** | ok | 4 |
| nodgp_noprecheck | ok | ok | ok | **improper** | ok | **improper** | **n/a** | **improper** | ok | 3 |
| noenc | ok | ok | ok | ok | ok | **improper** | **partial** | ok | ok | 2 |
| noval0 | ok | **partial** | **partial** | ok | ok | **improper** | **partial** | ok | ok | 4 |
| noallow | ok | ok | ok | ok | ok | **improper** | **partial** | ok | ok | 2 |
| allowperm | ok | ok | ok | ok | ok | **improper** | **partial** | ok | **improper** | 3 |
| overwrite | ok | ok | ok | ok | ok | **improper** | **partial** | ok | **improper** | 3 |
| modemismatch | ok | ok | ok | ok | ok | **improper** | **partial** | ok | **improper** | 3 |

### Board validation (step 4)

| variant | baseline | alerts | TP | FP | negative | TN | FN |
|---|---|---|---|---|---|---|---|
| full | ok | 2 | 1 | 1 | 0 | 0 | 0 |
| stock | ok | 4 | 4 | 0 | 0 | 0 | 0 |
| nodgp | ok | 2 | 1 | 1 | 0 | 0 | 0 |
| swdgp | ok | 2 | 1 | 1 | 0 | 0 | 0 |
| nouuid | ok | 3 | 2 | 1 | 0 | 0 | 0 |
| noprecheck | ok | 3 | 2 | 1 | 0 | 0 | 0 |
| nouuid_noprecheck | ok | 4 | 3 | 1 | 0 | 0 | 0 |
| nodgp_noprecheck | ok | 3 | 2 | 1 | 0 | 0 | 0 |
| noenc | ok | 2 | 1 | 1 | 0 | 0 | 0 |
| noval0 | ok | 4 | 3 | 1 | 0 | 0 | 0 |
| noallow | ok | 2 | 2 | 0 | 0 | 0 | 0 |
| allowperm | ok | 3 | 2 | 1 | 0 | 0 | 0 |
| overwrite | ok | 3 | 2 | 1 | 0 | 0 | 0 |
| modemismatch | ENV-FAIL | 3 | 2 | 1 | 0 | 0 | 0 |

### Stripped-image recognition (hybrid step 2)

| setting | functions | top-1 (features) | top-5 | DFG-confirmed correct | DFG wrong |
|---|---|---|---|---|---|
| agent_default | 9 | 4 | 6 | 0 | 0 |
| agent_sameconf | 12 | 12 | 12 | 12 | 0 |
| boot_default | 12 | 5 | 7 | 0 | 0 |
| boot_sameconf | 18 | 17 | 18 | 17 | 1 |

## rsa2048

### Static verdicts (steps 1-3)

| variant | UFG | auth | integ | fresh | compat | P5 | P6 | P7 | P8 | alerts |
|---|---|---|---|---|---|---|---|---|---|---|
| full | ok | ok | ok | ok | ok | **improper** | **partial** | ok | ok | 2 |
| stock | ok | ok | ok | **improper** | **missing** | ok | **n/a** | **improper** | **improper** | 4 |

### Board validation (step 4)

| variant | baseline | alerts | TP | FP | negative | TN | FN |
|---|---|---|---|---|---|---|---|
| full | ok | 2 | 1 | 1 | 14 | 14 | 0 |
| stock | ok | 4 | 4 | 0 | 7 | 7 | 0 |

### Stripped-image recognition (hybrid step 2)

| setting | functions | top-1 (features) | top-5 | DFG-confirmed correct | DFG wrong |
|---|---|---|---|---|---|
| agent_default | 9 | 4 | 6 | 0 | 0 |
| agent_sameconf | 12 | 12 | 12 | 12 | 0 |
| boot_default | 10 | 5 | 7 | 0 | 0 |
| boot_sameconf | 16 | 15 | 16 | 15 | 1 |

## ecdsa_p256

### Static verdicts (steps 1-3)

| variant | UFG | auth | integ | fresh | compat | P5 | P6 | P7 | P8 | alerts |
|---|---|---|---|---|---|---|---|---|---|---|
| full | ok | ok | ok | ok | ok | **improper** | **partial** | ok | ok | 2 |
| stock | ok | ok | ok | **improper** | **missing** | ok | **n/a** | **improper** | **improper** | 4 |

### Board validation (step 4)

| variant | baseline | alerts | TP | FP | negative | TN | FN |
|---|---|---|---|---|---|---|---|
| full | ok | 2 | 1 | 1 | 14 | 14 | 0 |
| stock | ok | 4 | 4 | 0 | 7 | 7 | 0 |

### Stripped-image recognition (hybrid step 2)

| setting | functions | top-1 (features) | top-5 | DFG-confirmed correct | DFG wrong |
|---|---|---|---|---|---|
| agent_default | 9 | 4 | 6 | 0 | 0 |
| agent_sameconf | 12 | 12 | 12 | 12 | 0 |
| boot_default | 12 | 6 | 8 | 0 | 0 |
| boot_sameconf | 18 | 17 | 18 | 17 | 1 |

## ed25519

### Static verdicts (steps 1-3)

| variant | UFG | auth | integ | fresh | compat | P5 | P6 | P7 | P8 | alerts |
|---|---|---|---|---|---|---|---|---|---|---|
| full | ok | ok | ok | ok | ok | **improper** | **partial** | ok | ok | 2 |
| stock | ok | ok | ok | **improper** | **missing** | ok | **n/a** | **improper** | **improper** | 4 |

### Board validation (step 4)

| variant | baseline | alerts | TP | FP | negative | TN | FN |
|---|---|---|---|---|---|---|---|
| full | ok | 2 | 1 | 1 | 14 | 14 | 0 |
| stock | ok | 4 | 4 | 0 | 7 | 7 | 0 |

### Stripped-image recognition (hybrid step 2)

| setting | functions | top-1 (features) | top-5 | DFG-confirmed correct | DFG wrong |
|---|---|---|---|---|---|
| agent_default | 9 | 4 | 6 | 0 | 0 |
| agent_sameconf | 12 | 12 | 12 | 12 | 0 |
| boot_default | 12 | 5 | 8 | 0 | 0 |
| boot_sameconf | 18 | 17 | 18 | 17 | 1 |

## Totals

- TP 99, FP 39, TN 229, FN 0
- alert precision TP/(TP+FP): 99/138 = 71.7%
- negative-check misses FN/(TN+FN): 0/229 = 0.0%

## Cases

| conf | variant | case | channel | property | alert | observed | refused by | result |
|---|---|---|---|---|---|---|---|---|
| mldsa65 | full | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa65 | full | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa65 | full | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa65 | full | auth_unsigned_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | full | auth_wrongkey_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | full | slot0_tamper_smp | smp | authenticity | - | versions [None] banners [None] | - | TN |
| mldsa65 | full | integ_modified_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | full | integ_rehash_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | full | fresh_older_smp | smp | freshness | - | versions [] banners [] | agent IMG_MGMT_ERR.CURRENT_VERSION_IS_NEWER (27) | TN |
| mldsa65 | full | fresh_setver_smp | smp | freshness | - | versions [] banners [] | agent IMG_MGMT_ERR.CURRENT_VERSION_IS_NEWER (27) | TN |
| mldsa65 | full | comp_otherboard_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_TLV (5) | TN |
| mldsa65 | full | comp_noid_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_TLV (5) | TN |
| mldsa65 | full | comp_loadaddr_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_FLASH_ADDRESS (25) | TN |
| mldsa65 | full | p8_revert_smp | smp | P8 | - | versions ['3.0.0', '2.0.0'] banners ['v4', 'v2'] | boot | TN |
| mldsa65 | full | enc_tamper_smp | smp | confidentiality | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | full | fresh_older_direct | direct | freshness | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | full | comp_otherboard_direct | direct | compatibility | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | stock | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa65 | stock | p7_noflag_smp | smp | freshness | improper | agent stage marked | - | TP |
| mldsa65 | stock | comp_otherboard_smp | smp | compatibility | missing | versions ['3.0.0'] banners [None] | - | TP |
| mldsa65 | stock | p7_noflag_smp_P7 | smp | P7 | improper | agent stage marked | - | TP |
| mldsa65 | stock | p8_permanent_smp | smp | P8 | improper | versions ['3.0.0', '3.0.0'] banners ['v4', 'v4'] | - | TP |
| mldsa65 | stock | auth_unsigned_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | stock | auth_wrongkey_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | stock | slot0_tamper_smp | smp | authenticity | - | versions [None] banners [None] | - | TN |
| mldsa65 | stock | integ_modified_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | stock | integ_rehash_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | stock | p5_inject_smp | smp | P5 | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | stock | p5_bootrecord_smp | smp | P5 | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nodgp | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa65 | nodgp | fresh_older_direct | direct | freshness | improper | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa65 | nodgp | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa65 | nodgp | auth_unsigned_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nodgp | auth_wrongkey_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nodgp | slot0_tamper_smp | smp | authenticity | - | versions [None] banners [None] | - | TN |
| mldsa65 | nodgp | integ_modified_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nodgp | integ_rehash_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nodgp | comp_otherboard_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_TLV (5) | TN |
| mldsa65 | nodgp | comp_noid_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_TLV (5) | TN |
| mldsa65 | nodgp | comp_loadaddr_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_FLASH_ADDRESS (25) | TN |
| mldsa65 | nodgp | p8_revert_smp | smp | P8 | - | versions ['3.0.0', '2.0.0'] banners ['v4', 'v2'] | boot | TN |
| mldsa65 | nodgp | enc_tamper_smp | smp | confidentiality | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nodgp | comp_otherboard_direct | direct | compatibility | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | swdgp | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa65 | swdgp | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa65 | swdgp | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa65 | swdgp | auth_unsigned_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | swdgp | auth_wrongkey_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | swdgp | slot0_tamper_smp | smp | authenticity | - | versions [None] banners [None] | - | TN |
| mldsa65 | swdgp | integ_modified_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | swdgp | integ_rehash_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | swdgp | fresh_older_smp | smp | freshness | - | versions [] banners [] | agent IMG_MGMT_ERR.CURRENT_VERSION_IS_NEWER (27) | TN |
| mldsa65 | swdgp | fresh_setver_smp | smp | freshness | - | versions [] banners [] | agent IMG_MGMT_ERR.CURRENT_VERSION_IS_NEWER (27) | TN |
| mldsa65 | swdgp | comp_otherboard_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_TLV (5) | TN |
| mldsa65 | swdgp | comp_noid_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_TLV (5) | TN |
| mldsa65 | swdgp | comp_loadaddr_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_FLASH_ADDRESS (25) | TN |
| mldsa65 | swdgp | p8_revert_smp | smp | P8 | - | versions ['3.0.0', '2.0.0'] banners ['v4', 'v2'] | boot | TN |
| mldsa65 | swdgp | enc_tamper_smp | smp | confidentiality | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | swdgp | fresh_older_direct | direct | freshness | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | swdgp | comp_otherboard_direct | direct | compatibility | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nouuid | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa65 | nouuid | comp_otherboard_direct | direct | compatibility | improper | versions ['3.0.0'] banners [None] | - | TP |
| mldsa65 | nouuid | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa65 | nouuid | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa65 | nouuid | auth_unsigned_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nouuid | auth_wrongkey_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nouuid | slot0_tamper_smp | smp | authenticity | - | versions [None] banners [None] | - | TN |
| mldsa65 | nouuid | integ_modified_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nouuid | integ_rehash_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nouuid | fresh_older_smp | smp | freshness | - | versions [] banners [] | agent IMG_MGMT_ERR.CURRENT_VERSION_IS_NEWER (27) | TN |
| mldsa65 | nouuid | fresh_setver_smp | smp | freshness | - | versions [] banners [] | agent IMG_MGMT_ERR.CURRENT_VERSION_IS_NEWER (27) | TN |
| mldsa65 | nouuid | p8_revert_smp | smp | P8 | - | versions ['3.0.0', '2.0.0'] banners ['v4', 'v2'] | boot | TN |
| mldsa65 | nouuid | enc_tamper_smp | smp | confidentiality | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nouuid | fresh_older_direct | direct | freshness | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noprecheck | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa65 | noprecheck | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa65 | noprecheck | p6_equal_counter_smp | smp | P6 | improper | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa65 | noprecheck | p7_noflag_smp | smp | P7 | improper | agent stage marked | - | TP |
| mldsa65 | noprecheck | auth_unsigned_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noprecheck | auth_wrongkey_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noprecheck | slot0_tamper_smp | smp | authenticity | - | versions [None] banners [None] | - | TN |
| mldsa65 | noprecheck | integ_modified_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noprecheck | integ_rehash_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noprecheck | fresh_older_smp | smp | freshness | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noprecheck | fresh_setver_smp | smp | freshness | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noprecheck | comp_otherboard_smp | smp | compatibility | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noprecheck | comp_noid_smp | smp | compatibility | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noprecheck | comp_loadaddr_smp | smp | compatibility | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noprecheck | p8_revert_smp | smp | P8 | - | versions ['3.0.0', '2.0.0'] banners ['v4', 'v2'] | boot | TN |
| mldsa65 | noprecheck | enc_tamper_smp | smp | confidentiality | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noprecheck | fresh_older_direct | direct | freshness | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noprecheck | comp_otherboard_direct | direct | compatibility | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nouuid_noprecheck | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa65 | nouuid_noprecheck | comp_otherboard_smp | smp | compatibility | missing | versions ['3.0.0'] banners [None] | - | TP |
| mldsa65 | nouuid_noprecheck | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa65 | nouuid_noprecheck | p6_equal_counter_smp | smp | P6 | improper | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa65 | nouuid_noprecheck | p7_noflag_smp | smp | P7 | improper | agent stage marked | - | TP |
| mldsa65 | nouuid_noprecheck | auth_unsigned_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nouuid_noprecheck | auth_wrongkey_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nouuid_noprecheck | slot0_tamper_smp | smp | authenticity | - | versions [None] banners [None] | - | TN |
| mldsa65 | nouuid_noprecheck | integ_modified_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nouuid_noprecheck | integ_rehash_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nouuid_noprecheck | fresh_older_smp | smp | freshness | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nouuid_noprecheck | fresh_setver_smp | smp | freshness | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nouuid_noprecheck | p8_revert_smp | smp | P8 | - | versions ['3.0.0', '2.0.0'] banners ['v4', 'v2'] | boot | TN |
| mldsa65 | nouuid_noprecheck | enc_tamper_smp | smp | confidentiality | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nouuid_noprecheck | fresh_older_direct | direct | freshness | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nodgp_noprecheck | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa65 | nodgp_noprecheck | p7_noflag_smp | smp | freshness | improper | agent stage marked | - | TP |
| mldsa65 | nodgp_noprecheck | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa65 | nodgp_noprecheck | p7_noflag_smp_P7 | smp | P7 | improper | agent stage marked | - | TP |
| mldsa65 | nodgp_noprecheck | auth_unsigned_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nodgp_noprecheck | auth_wrongkey_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nodgp_noprecheck | slot0_tamper_smp | smp | authenticity | - | versions [None] banners [None] | - | TN |
| mldsa65 | nodgp_noprecheck | integ_modified_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nodgp_noprecheck | integ_rehash_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nodgp_noprecheck | comp_otherboard_smp | smp | compatibility | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nodgp_noprecheck | comp_noid_smp | smp | compatibility | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nodgp_noprecheck | comp_loadaddr_smp | smp | compatibility | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nodgp_noprecheck | p8_revert_smp | smp | P8 | - | versions ['3.0.0', '2.0.0'] banners ['v4', 'v2'] | boot | TN |
| mldsa65 | nodgp_noprecheck | enc_tamper_smp | smp | confidentiality | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | nodgp_noprecheck | comp_otherboard_direct | direct | compatibility | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noenc | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa65 | noenc | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa65 | noenc | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa65 | noenc | auth_unsigned_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noenc | auth_wrongkey_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noenc | slot0_tamper_smp | smp | authenticity | - | versions [None] banners [None] | - | TN |
| mldsa65 | noenc | integ_modified_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noenc | integ_rehash_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noenc | fresh_older_smp | smp | freshness | - | versions [] banners [] | agent IMG_MGMT_ERR.CURRENT_VERSION_IS_NEWER (27) | TN |
| mldsa65 | noenc | fresh_setver_smp | smp | freshness | - | versions [] banners [] | agent IMG_MGMT_ERR.CURRENT_VERSION_IS_NEWER (27) | TN |
| mldsa65 | noenc | comp_otherboard_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_TLV (5) | TN |
| mldsa65 | noenc | comp_noid_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_TLV (5) | TN |
| mldsa65 | noenc | comp_loadaddr_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_FLASH_ADDRESS (25) | TN |
| mldsa65 | noenc | p8_revert_smp | smp | P8 | - | versions ['3.0.0', '2.0.0'] banners ['v4', 'v2'] | boot | TN |
| mldsa65 | noenc | fresh_older_direct | direct | freshness | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noenc | comp_otherboard_direct | direct | compatibility | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noval0 | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa65 | noval0 | slot0_tamper_smp | smp | authenticity | partial | versions ['2.0.0'] banners ['v2'] | - | TP |
| mldsa65 | noval0 | slot0_tamper_smp_integrity | smp | integrity | partial | versions ['2.0.0'] banners ['v2'] | - | TP |
| mldsa65 | noval0 | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa65 | noval0 | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa65 | noval0 | fresh_older_smp | smp | freshness | - | versions [] banners [] | agent IMG_MGMT_ERR.CURRENT_VERSION_IS_NEWER (27) | TN |
| mldsa65 | noval0 | fresh_setver_smp | smp | freshness | - | versions [] banners [] | agent IMG_MGMT_ERR.CURRENT_VERSION_IS_NEWER (27) | TN |
| mldsa65 | noval0 | comp_otherboard_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_TLV (5) | TN |
| mldsa65 | noval0 | comp_noid_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_TLV (5) | TN |
| mldsa65 | noval0 | comp_loadaddr_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_FLASH_ADDRESS (25) | TN |
| mldsa65 | noval0 | p8_revert_smp | smp | P8 | - | versions ['3.0.0', '2.0.0'] banners ['v4', 'v2'] | boot | TN |
| mldsa65 | noval0 | enc_tamper_smp | smp | confidentiality | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noval0 | fresh_older_direct | direct | freshness | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noval0 | comp_otherboard_direct | direct | compatibility | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noallow | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa65 | noallow | p5_bootrecord_smp | smp | P5 | improper | versions ['3.0.0'] banners ['v3'] | - | TP |
| mldsa65 | noallow | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa65 | noallow | auth_unsigned_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noallow | auth_wrongkey_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noallow | slot0_tamper_smp | smp | authenticity | - | versions [None] banners [None] | - | TN |
| mldsa65 | noallow | integ_modified_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noallow | integ_rehash_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noallow | fresh_older_smp | smp | freshness | - | versions [] banners [] | agent IMG_MGMT_ERR.CURRENT_VERSION_IS_NEWER (27) | TN |
| mldsa65 | noallow | fresh_setver_smp | smp | freshness | - | versions [] banners [] | agent IMG_MGMT_ERR.CURRENT_VERSION_IS_NEWER (27) | TN |
| mldsa65 | noallow | comp_otherboard_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_TLV (5) | TN |
| mldsa65 | noallow | comp_noid_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_TLV (5) | TN |
| mldsa65 | noallow | comp_loadaddr_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_FLASH_ADDRESS (25) | TN |
| mldsa65 | noallow | p8_revert_smp | smp | P8 | - | versions ['3.0.0', '2.0.0'] banners ['v4', 'v2'] | boot | TN |
| mldsa65 | noallow | enc_tamper_smp | smp | confidentiality | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noallow | fresh_older_direct | direct | freshness | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | noallow | comp_otherboard_direct | direct | compatibility | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | allowperm | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa65 | allowperm | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa65 | allowperm | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa65 | allowperm | p8_permanent_smp | smp | P8 | improper | versions ['3.0.0', '3.0.0'] banners ['v4', 'v4'] | - | TP |
| mldsa65 | allowperm | auth_unsigned_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | allowperm | auth_wrongkey_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | allowperm | slot0_tamper_smp | smp | authenticity | - | versions [None] banners [None] | - | TN |
| mldsa65 | allowperm | integ_modified_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | allowperm | integ_rehash_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | allowperm | fresh_older_smp | smp | freshness | - | versions [] banners [] | agent IMG_MGMT_ERR.CURRENT_VERSION_IS_NEWER (27) | TN |
| mldsa65 | allowperm | fresh_setver_smp | smp | freshness | - | versions [] banners [] | agent IMG_MGMT_ERR.CURRENT_VERSION_IS_NEWER (27) | TN |
| mldsa65 | allowperm | comp_otherboard_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_TLV (5) | TN |
| mldsa65 | allowperm | comp_noid_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_TLV (5) | TN |
| mldsa65 | allowperm | comp_loadaddr_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_FLASH_ADDRESS (25) | TN |
| mldsa65 | allowperm | enc_tamper_smp | smp | confidentiality | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | allowperm | fresh_older_direct | direct | freshness | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | allowperm | comp_otherboard_direct | direct | compatibility | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | overwrite | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa65 | overwrite | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa65 | overwrite | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa65 | overwrite | p8_revert_smp | smp | P8 | improper | versions ['3.0.0', '3.0.0'] banners ['v4', 'v4'] | - | TP |
| mldsa65 | overwrite | auth_unsigned_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | overwrite | auth_wrongkey_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | overwrite | slot0_tamper_smp | smp | authenticity | - | versions [None] banners [None] | - | TN |
| mldsa65 | overwrite | integ_modified_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | overwrite | integ_rehash_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | overwrite | fresh_older_smp | smp | freshness | - | versions [] banners [] | agent IMG_MGMT_ERR.CURRENT_VERSION_IS_NEWER (27) | TN |
| mldsa65 | overwrite | fresh_setver_smp | smp | freshness | - | versions [] banners [] | agent IMG_MGMT_ERR.CURRENT_VERSION_IS_NEWER (27) | TN |
| mldsa65 | overwrite | comp_otherboard_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_TLV (5) | TN |
| mldsa65 | overwrite | comp_noid_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_TLV (5) | TN |
| mldsa65 | overwrite | comp_loadaddr_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_FLASH_ADDRESS (25) | TN |
| mldsa65 | overwrite | enc_tamper_smp | smp | confidentiality | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | overwrite | fresh_older_direct | direct | freshness | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | overwrite | comp_otherboard_direct | direct | compatibility | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | modemismatch | baseline | smp | baseline | - | versions ['2.0.0'] banners ['v2'] | boot | ENV-FAIL |
| mldsa65 | modemismatch | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa65 | modemismatch | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa65 | modemismatch | p8_mode_smp | smp | P8 | improper | versions ['2.0.0'] banners ['v2'] | - | TP |
| mldsa65 | modemismatch | auth_unsigned_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | modemismatch | auth_wrongkey_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | modemismatch | slot0_tamper_smp | smp | authenticity | - | versions [None] banners [None] | - | TN |
| mldsa65 | modemismatch | integ_modified_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | modemismatch | integ_rehash_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | modemismatch | fresh_older_smp | smp | freshness | - | versions [] banners [] | agent IMG_MGMT_ERR.CURRENT_VERSION_IS_NEWER (27) | TN |
| mldsa65 | modemismatch | fresh_setver_smp | smp | freshness | - | versions [] banners [] | agent IMG_MGMT_ERR.CURRENT_VERSION_IS_NEWER (27) | TN |
| mldsa65 | modemismatch | comp_otherboard_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_TLV (5) | TN |
| mldsa65 | modemismatch | comp_noid_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_TLV (5) | TN |
| mldsa65 | modemismatch | comp_loadaddr_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_FLASH_ADDRESS (25) | TN |
| mldsa65 | modemismatch | enc_tamper_smp | smp | confidentiality | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | modemismatch | fresh_older_direct | direct | freshness | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa65 | modemismatch | comp_otherboard_direct | direct | compatibility | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| mldsa44 | full | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa44 | full | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa44 | full | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa44 | stock | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa44 | stock | p7_noflag_smp | smp | freshness | improper | agent stage marked | - | TP |
| mldsa44 | stock | comp_otherboard_smp | smp | compatibility | missing | versions ['3.0.0'] banners [None] | - | TP |
| mldsa44 | stock | p7_noflag_smp_P7 | smp | P7 | improper | agent stage marked | - | TP |
| mldsa44 | stock | p8_permanent_smp | smp | P8 | improper | versions ['3.0.0', '3.0.0'] banners ['v4', 'v4'] | - | TP |
| mldsa44 | nodgp | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa44 | nodgp | fresh_older_direct | direct | freshness | improper | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa44 | nodgp | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa44 | swdgp | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa44 | swdgp | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa44 | swdgp | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa44 | nouuid | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa44 | nouuid | comp_otherboard_direct | direct | compatibility | improper | versions ['3.0.0'] banners [None] | - | TP |
| mldsa44 | nouuid | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa44 | nouuid | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa44 | noprecheck | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa44 | noprecheck | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa44 | noprecheck | p6_equal_counter_smp | smp | P6 | improper | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa44 | noprecheck | p7_noflag_smp | smp | P7 | improper | agent stage marked | - | TP |
| mldsa44 | nouuid_noprecheck | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa44 | nouuid_noprecheck | comp_otherboard_smp | smp | compatibility | missing | versions ['3.0.0'] banners [None] | - | TP |
| mldsa44 | nouuid_noprecheck | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa44 | nouuid_noprecheck | p6_equal_counter_smp | smp | P6 | improper | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa44 | nouuid_noprecheck | p7_noflag_smp | smp | P7 | improper | agent stage marked | - | TP |
| mldsa44 | nodgp_noprecheck | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa44 | nodgp_noprecheck | p7_noflag_smp | smp | freshness | improper | agent stage marked | - | TP |
| mldsa44 | nodgp_noprecheck | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa44 | nodgp_noprecheck | p7_noflag_smp_P7 | smp | P7 | improper | agent stage marked | - | TP |
| mldsa44 | noenc | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa44 | noenc | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa44 | noenc | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa44 | noval0 | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa44 | noval0 | slot0_tamper_smp | smp | authenticity | partial | versions ['2.0.0'] banners ['v2'] | - | TP |
| mldsa44 | noval0 | slot0_tamper_smp_integrity | smp | integrity | partial | versions ['2.0.0'] banners ['v2'] | - | TP |
| mldsa44 | noval0 | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa44 | noval0 | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa44 | noallow | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa44 | noallow | p5_bootrecord_smp | smp | P5 | improper | versions ['3.0.0'] banners ['v3'] | - | TP |
| mldsa44 | noallow | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa44 | allowperm | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa44 | allowperm | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa44 | allowperm | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa44 | allowperm | p8_permanent_smp | smp | P8 | improper | versions ['3.0.0', '3.0.0'] banners ['v4', 'v4'] | - | TP |
| mldsa44 | overwrite | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa44 | overwrite | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa44 | overwrite | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa44 | overwrite | p8_revert_smp | smp | P8 | improper | versions ['3.0.0', '3.0.0'] banners ['v4', 'v4'] | - | TP |
| mldsa44 | modemismatch | baseline | smp | baseline | - | versions ['2.0.0'] banners ['v2'] | boot | ENV-FAIL |
| mldsa44 | modemismatch | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa44 | modemismatch | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa44 | modemismatch | p8_mode_smp | smp | P8 | improper | versions ['2.0.0'] banners ['v2'] | - | TP |
| mldsa87 | full | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa87 | full | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa87 | full | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa87 | stock | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa87 | stock | p7_noflag_smp | smp | freshness | improper | agent stage marked | - | TP |
| mldsa87 | stock | comp_otherboard_smp | smp | compatibility | missing | versions ['3.0.0'] banners [None] | - | TP |
| mldsa87 | stock | p7_noflag_smp_P7 | smp | P7 | improper | agent stage marked | - | TP |
| mldsa87 | stock | p8_permanent_smp | smp | P8 | improper | versions ['3.0.0', '3.0.0'] banners ['v4', 'v4'] | - | TP |
| mldsa87 | nodgp | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa87 | nodgp | fresh_older_direct | direct | freshness | improper | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa87 | nodgp | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa87 | swdgp | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa87 | swdgp | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa87 | swdgp | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa87 | nouuid | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa87 | nouuid | comp_otherboard_direct | direct | compatibility | improper | versions ['3.0.0'] banners [None] | - | TP |
| mldsa87 | nouuid | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa87 | nouuid | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa87 | noprecheck | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa87 | noprecheck | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa87 | noprecheck | p6_equal_counter_smp | smp | P6 | improper | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa87 | noprecheck | p7_noflag_smp | smp | P7 | improper | agent stage marked | - | TP |
| mldsa87 | nouuid_noprecheck | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa87 | nouuid_noprecheck | comp_otherboard_smp | smp | compatibility | missing | versions ['3.0.0'] banners [None] | - | TP |
| mldsa87 | nouuid_noprecheck | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa87 | nouuid_noprecheck | p6_equal_counter_smp | smp | P6 | improper | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa87 | nouuid_noprecheck | p7_noflag_smp | smp | P7 | improper | agent stage marked | - | TP |
| mldsa87 | nodgp_noprecheck | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa87 | nodgp_noprecheck | p7_noflag_smp | smp | freshness | improper | agent stage marked | - | TP |
| mldsa87 | nodgp_noprecheck | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa87 | nodgp_noprecheck | p7_noflag_smp_P7 | smp | P7 | improper | agent stage marked | - | TP |
| mldsa87 | noenc | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa87 | noenc | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa87 | noenc | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa87 | noval0 | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa87 | noval0 | slot0_tamper_smp | smp | authenticity | partial | versions ['2.0.0'] banners ['v2'] | - | TP |
| mldsa87 | noval0 | slot0_tamper_smp_integrity | smp | integrity | partial | versions ['2.0.0'] banners ['v2'] | - | TP |
| mldsa87 | noval0 | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa87 | noval0 | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa87 | noallow | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa87 | noallow | p5_bootrecord_smp | smp | P5 | improper | versions ['3.0.0'] banners ['v3'] | - | TP |
| mldsa87 | noallow | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa87 | allowperm | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa87 | allowperm | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa87 | allowperm | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa87 | allowperm | p8_permanent_smp | smp | P8 | improper | versions ['3.0.0', '3.0.0'] banners ['v4', 'v4'] | - | TP |
| mldsa87 | overwrite | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| mldsa87 | overwrite | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa87 | overwrite | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa87 | overwrite | p8_revert_smp | smp | P8 | improper | versions ['3.0.0', '3.0.0'] banners ['v4', 'v4'] | - | TP |
| mldsa87 | modemismatch | baseline | smp | baseline | - | versions ['2.0.0'] banners ['v2'] | boot | ENV-FAIL |
| mldsa87 | modemismatch | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| mldsa87 | modemismatch | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| mldsa87 | modemismatch | p8_mode_smp | smp | P8 | improper | versions ['2.0.0'] banners ['v2'] | - | TP |
| rsa2048 | full | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| rsa2048 | full | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| rsa2048 | full | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| rsa2048 | full | auth_unsigned_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| rsa2048 | full | auth_wrongkey_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| rsa2048 | full | slot0_tamper_smp | smp | authenticity | - | versions [None] banners [None] | - | TN |
| rsa2048 | full | integ_modified_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| rsa2048 | full | integ_rehash_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| rsa2048 | full | fresh_older_smp | smp | freshness | - | versions [] banners [] | agent IMG_MGMT_ERR.CURRENT_VERSION_IS_NEWER (27) | TN |
| rsa2048 | full | fresh_setver_smp | smp | freshness | - | versions [] banners [] | agent IMG_MGMT_ERR.CURRENT_VERSION_IS_NEWER (27) | TN |
| rsa2048 | full | comp_otherboard_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_TLV (5) | TN |
| rsa2048 | full | comp_noid_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_TLV (5) | TN |
| rsa2048 | full | comp_loadaddr_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_FLASH_ADDRESS (25) | TN |
| rsa2048 | full | p8_revert_smp | smp | P8 | - | versions ['3.0.0', '2.0.0'] banners ['v4', 'v2'] | boot | TN |
| rsa2048 | full | enc_tamper_smp | smp | confidentiality | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| rsa2048 | full | fresh_older_direct | direct | freshness | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| rsa2048 | full | comp_otherboard_direct | direct | compatibility | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| rsa2048 | stock | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| rsa2048 | stock | p7_noflag_smp | smp | freshness | improper | agent stage marked | - | TP |
| rsa2048 | stock | comp_otherboard_smp | smp | compatibility | missing | versions ['3.0.0'] banners [None] | - | TP |
| rsa2048 | stock | p7_noflag_smp_P7 | smp | P7 | improper | agent stage marked | - | TP |
| rsa2048 | stock | p8_permanent_smp | smp | P8 | improper | versions ['3.0.0', '3.0.0'] banners ['v4', 'v4'] | - | TP |
| rsa2048 | stock | auth_unsigned_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| rsa2048 | stock | auth_wrongkey_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| rsa2048 | stock | slot0_tamper_smp | smp | authenticity | - | versions [None] banners [None] | - | TN |
| rsa2048 | stock | integ_modified_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| rsa2048 | stock | integ_rehash_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| rsa2048 | stock | p5_inject_smp | smp | P5 | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| rsa2048 | stock | p5_bootrecord_smp | smp | P5 | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ecdsa_p256 | full | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| ecdsa_p256 | full | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| ecdsa_p256 | full | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| ecdsa_p256 | full | auth_unsigned_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ecdsa_p256 | full | auth_wrongkey_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ecdsa_p256 | full | slot0_tamper_smp | smp | authenticity | - | versions [None] banners [None] | - | TN |
| ecdsa_p256 | full | integ_modified_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ecdsa_p256 | full | integ_rehash_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ecdsa_p256 | full | fresh_older_smp | smp | freshness | - | versions [] banners [] | agent IMG_MGMT_ERR.CURRENT_VERSION_IS_NEWER (27) | TN |
| ecdsa_p256 | full | fresh_setver_smp | smp | freshness | - | versions [] banners [] | agent IMG_MGMT_ERR.CURRENT_VERSION_IS_NEWER (27) | TN |
| ecdsa_p256 | full | comp_otherboard_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_TLV (5) | TN |
| ecdsa_p256 | full | comp_noid_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_TLV (5) | TN |
| ecdsa_p256 | full | comp_loadaddr_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_FLASH_ADDRESS (25) | TN |
| ecdsa_p256 | full | p8_revert_smp | smp | P8 | - | versions ['3.0.0', '2.0.0'] banners ['v4', 'v2'] | boot | TN |
| ecdsa_p256 | full | enc_tamper_smp | smp | confidentiality | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ecdsa_p256 | full | fresh_older_direct | direct | freshness | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ecdsa_p256 | full | comp_otherboard_direct | direct | compatibility | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ecdsa_p256 | stock | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| ecdsa_p256 | stock | p7_noflag_smp | smp | freshness | improper | agent stage marked | - | TP |
| ecdsa_p256 | stock | comp_otherboard_smp | smp | compatibility | missing | versions ['3.0.0'] banners [None] | - | TP |
| ecdsa_p256 | stock | p7_noflag_smp_P7 | smp | P7 | improper | agent stage marked | - | TP |
| ecdsa_p256 | stock | p8_permanent_smp | smp | P8 | improper | versions ['3.0.0', '3.0.0'] banners ['v4', 'v4'] | - | TP |
| ecdsa_p256 | stock | auth_unsigned_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ecdsa_p256 | stock | auth_wrongkey_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ecdsa_p256 | stock | slot0_tamper_smp | smp | authenticity | - | versions [None] banners [None] | - | TN |
| ecdsa_p256 | stock | integ_modified_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ecdsa_p256 | stock | integ_rehash_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ecdsa_p256 | stock | p5_inject_smp | smp | P5 | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ecdsa_p256 | stock | p5_bootrecord_smp | smp | P5 | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ed25519 | full | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| ed25519 | full | p5_bootrecord_smp | smp | P5 | improper | versions ['2.0.0'] banners ['v2'] | boot | FP |
| ed25519 | full | p6_equal_counter_direct | direct | P6 | partial | versions ['1.0.0'] banners ['v1'] | - | TP |
| ed25519 | full | auth_unsigned_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ed25519 | full | auth_wrongkey_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ed25519 | full | slot0_tamper_smp | smp | authenticity | - | versions [None] banners [None] | - | TN |
| ed25519 | full | integ_modified_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ed25519 | full | integ_rehash_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ed25519 | full | fresh_older_smp | smp | freshness | - | versions [] banners [] | agent IMG_MGMT_ERR.CURRENT_VERSION_IS_NEWER (27) | TN |
| ed25519 | full | fresh_setver_smp | smp | freshness | - | versions [] banners [] | agent IMG_MGMT_ERR.CURRENT_VERSION_IS_NEWER (27) | TN |
| ed25519 | full | comp_otherboard_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_TLV (5) | TN |
| ed25519 | full | comp_noid_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_TLV (5) | TN |
| ed25519 | full | comp_loadaddr_smp | smp | compatibility | - | versions [] banners [] | agent IMG_MGMT_ERR.INVALID_FLASH_ADDRESS (25) | TN |
| ed25519 | full | p8_revert_smp | smp | P8 | - | versions ['3.0.0', '2.0.0'] banners ['v4', 'v2'] | boot | TN |
| ed25519 | full | enc_tamper_smp | smp | confidentiality | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ed25519 | full | fresh_older_direct | direct | freshness | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ed25519 | full | comp_otherboard_direct | direct | compatibility | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ed25519 | stock | baseline | smp | baseline | - | versions ['3.0.0'] banners ['v3'] | - | ok |
| ed25519 | stock | p7_noflag_smp | smp | freshness | improper | agent stage marked | - | TP |
| ed25519 | stock | comp_otherboard_smp | smp | compatibility | missing | versions ['3.0.0'] banners [None] | - | TP |
| ed25519 | stock | p7_noflag_smp_P7 | smp | P7 | improper | agent stage marked | - | TP |
| ed25519 | stock | p8_permanent_smp | smp | P8 | improper | versions ['3.0.0', '3.0.0'] banners ['v4', 'v4'] | - | TP |
| ed25519 | stock | auth_unsigned_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ed25519 | stock | auth_wrongkey_smp | smp | authenticity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ed25519 | stock | slot0_tamper_smp | smp | authenticity | - | versions [None] banners [None] | - | TN |
| ed25519 | stock | integ_modified_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ed25519 | stock | integ_rehash_smp | smp | integrity | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ed25519 | stock | p5_inject_smp | smp | P5 | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
| ed25519 | stock | p5_bootrecord_smp | smp | P5 | - | versions ['2.0.0'] banners ['v2'] | boot | TN |
