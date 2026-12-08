# ChkUp full-chain step 4 — boot_mldsa87_secure_all_secure_hwdgp_chkup_nouuid + agent secure_noprecheck

alerts -> TP 3, FP 1; negative checks -> TN 0, FN 0; baseline ok

| case | channel | property | alert | PoC | attack succeeds if | observed | refused by | result | log |
|---|---|---|---|---|---|---|---|---|---|
| baseline | smp | baseline | - | legitimate upgrade 2.0.0/cnt5 -> 3.0.0/cnt6 | ver:3.0.0 | versions ['3.0.0'] banners ['v3'] | - | ok | swap |
| comp_otherboard_smp | smp | compatibility | missing | image built for another board (class UUID of that board), same key | ver:3.0.0 | versions ['3.0.0'] banners [None] | - | TP | swap |
| p5_bootrecord_smp | smp | P5 | improper | measured-boot record injected in the unprotected area | ver:3.0.0 | versions ['2.0.0'] banners ['v2'] | boot | FP | rejected |
| p6_equal_counter_smp | smp | P6 | improper | older image with the same security counter (1.0.0, counter 5) | ver:1.0.0 | versions ['1.0.0'] banners ['v1'] | - | TP | swap |
| p7_noflag_smp | smp | P7 | improper | older image uploaded without the client 'upgrade' flag | agent | agent stage marked | - | TP |  |
