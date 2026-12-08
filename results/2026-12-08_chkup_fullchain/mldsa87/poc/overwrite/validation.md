# ChkUp full-chain step 4 — boot_mldsa87_secure_all_secure_hwdgp_chkup_overwrite + agent secure_overwrite

alerts -> TP 2, FP 1; negative checks -> TN 0, FN 0; baseline ok

| case | channel | property | alert | PoC | attack succeeds if | observed | refused by | result | log |
|---|---|---|---|---|---|---|---|---|---|
| baseline | smp | baseline | - | legitimate upgrade 2.0.0/cnt5 -> 3.0.0/cnt6 | ver:3.0.0 | versions ['3.0.0'] banners ['v3'] | - | ok | counter-update |
| p5_bootrecord_smp | smp | P5 | improper | measured-boot record injected in the unprotected area | ver:3.0.0 | versions ['2.0.0'] banners ['v2'] | boot | FP | rejected |
| p6_equal_counter_direct | direct | P6 | partial | older image with the same security counter (1.0.0, counter 5) | ver:1.0.0 | versions ['1.0.0'] banners ['v1'] | - | TP |  |
| p8_revert_smp | smp | P8 | improper | image that fails its self test (never confirms) | stays:3.0.0 | versions ['3.0.0', '3.0.0'] banners ['v4', 'v4'] | - | TP | counter-update |
