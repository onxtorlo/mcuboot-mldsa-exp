# ChkUp full-chain step 4 — boot_mldsa44_secure_all + agent secure_noprecheck

alerts -> TP 2, FP 1; negative checks -> TN 0, FN 0; baseline ok

| case | channel | property | alert | PoC | attack succeeds if | observed | refused by | result | log |
|---|---|---|---|---|---|---|---|---|---|
| baseline | smp | baseline | - | legitimate upgrade 2.0.0/cnt5 -> 3.0.0/cnt6 | ver:3.0.0 | versions ['3.0.0'] banners ['v3'] | - | ok | swap |
| p7_noflag_smp | smp | freshness | improper | older image uploaded without the client 'upgrade' flag | agent | agent stage marked | - | TP |  |
| p5_bootrecord_smp | smp | P5 | improper | measured-boot record injected in the unprotected area | ver:3.0.0 | versions ['2.0.0'] banners ['v2'] | boot | FP | rejected |
| p7_noflag_smp_P7 | smp | P7 | improper | older image uploaded without the client 'upgrade' flag | agent | agent stage marked | - | TP |  |
