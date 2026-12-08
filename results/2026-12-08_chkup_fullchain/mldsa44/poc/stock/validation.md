# ChkUp full-chain step 4 — boot_mldsa44 + agent stock

alerts -> TP 4, FP 0; negative checks -> TN 0, FN 0; baseline ok

| case | channel | property | alert | PoC | attack succeeds if | observed | refused by | result | log |
|---|---|---|---|---|---|---|---|---|---|
| baseline | smp | baseline | - | legitimate upgrade 2.0.0/cnt5 -> 3.0.0/cnt6 | ver:3.0.0 | versions ['3.0.0'] banners ['v3'] | - | ok | swap |
| p7_noflag_smp | smp | freshness | improper | older image uploaded without the client 'upgrade' flag | agent | agent stage marked | - | TP |  |
| comp_otherboard_smp | smp | compatibility | missing | image built for another board (class UUID of that board), same key | ver:3.0.0 | versions ['3.0.0'] banners [None] | - | TP | swap |
| p7_noflag_smp_P7 | smp | P7 | improper | older image uploaded without the client 'upgrade' flag | agent | agent stage marked | - | TP |  |
| p8_permanent_smp | smp | P8 | improper | self-test-failing image confirmed permanently by the client | stays:3.0.0 | versions ['3.0.0', '3.0.0'] banners ['v4', 'v4'] | - | TP | swap |
