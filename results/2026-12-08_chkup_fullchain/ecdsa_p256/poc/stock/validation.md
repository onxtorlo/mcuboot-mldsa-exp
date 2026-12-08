# ChkUp full-chain step 4 — boot_ecdsa_p256 + agent stock

alerts -> TP 4, FP 0; negative checks -> TN 7, FN 0; baseline ok

| case | channel | property | alert | PoC | attack succeeds if | observed | refused by | result | log |
|---|---|---|---|---|---|---|---|---|---|
| baseline | smp | baseline | - | legitimate upgrade 2.0.0/cnt5 -> 3.0.0/cnt6 | ver:3.0.0 | versions ['3.0.0'] banners ['v3'] | - | ok | swap |
| p7_noflag_smp | smp | freshness | improper | older image uploaded without the client 'upgrade' flag | agent | agent stage marked | - | TP |  |
| comp_otherboard_smp | smp | compatibility | missing | image built for another board (class UUID of that board), same key | ver:3.0.0 | versions ['3.0.0'] banners [None] | - | TP | swap |
| p7_noflag_smp_P7 | smp | P7 | improper | older image uploaded without the client 'upgrade' flag | agent | agent stage marked | - | TP |  |
| p8_permanent_smp | smp | P8 | improper | self-test-failing image confirmed permanently by the client | stays:3.0.0 | versions ['3.0.0', '3.0.0'] banners ['v4', 'v4'] | - | TP | swap |
| auth_unsigned_smp | smp | authenticity | - | unsigned image (hash TLV only) | ver:3.0.0 | versions ['2.0.0'] banners ['v2'] | boot | TN | rejected |
| auth_wrongkey_smp | smp | authenticity | - | signed with another key of the same type | ver:3.0.0 | versions ['2.0.0'] banners ['v2'] | boot | TN | rejected |
| slot0_tamper_smp | smp | authenticity | - | running image (slot0) modified, no upgrade | tampered | versions [None] banners [None] | - | TN | rejected;no-bootable |
| integ_modified_smp | smp | integrity | - | payload modified, nothing else | tampered | versions ['2.0.0'] banners ['v2'] | boot | TN | rejected |
| integ_rehash_smp | smp | integrity | - | payload modified + SHA256 TLV replaced | tampered | versions ['2.0.0'] banners ['v2'] | boot | TN | rejected |
| p5_inject_smp | smp | P5 | - | SEC_CNT TLV injected in the unprotected area | ver:3.0.0 | versions ['2.0.0'] banners ['v2'] | boot | TN | rejected |
| p5_bootrecord_smp | smp | P5 | - | measured-boot record injected in the unprotected area | ver:3.0.0 | versions ['2.0.0'] banners ['v2'] | boot | TN | rejected |
