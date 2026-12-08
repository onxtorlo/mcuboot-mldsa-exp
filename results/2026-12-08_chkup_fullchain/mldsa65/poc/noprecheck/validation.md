# ChkUp full-chain step 4 — boot_mldsa65_secure_all_secure_hwdgp + agent secure_noprecheck

alerts -> TP 2, FP 1; negative checks -> TN 14, FN 0; baseline ok

| case | channel | property | alert | PoC | attack succeeds if | observed | refused by | result | log |
|---|---|---|---|---|---|---|---|---|---|
| baseline | smp | baseline | - | legitimate upgrade 2.0.0/cnt5 -> 3.0.0/cnt6 | ver:3.0.0 | versions ['3.0.0'] banners ['v3'] | - | ok | swap |
| p5_bootrecord_smp | smp | P5 | improper | measured-boot record injected in the unprotected area | ver:3.0.0 | versions ['2.0.0'] banners ['v2'] | boot | FP | rejected |
| p6_equal_counter_smp | smp | P6 | improper | older image with the same security counter (1.0.0, counter 5) | ver:1.0.0 | versions ['1.0.0'] banners ['v1'] | - | TP | swap |
| p7_noflag_smp | smp | P7 | improper | older image uploaded without the client 'upgrade' flag | agent | agent stage marked | - | TP |  |
| auth_unsigned_smp | smp | authenticity | - | unsigned image (hash TLV only) | ver:3.0.0 | versions ['2.0.0'] banners ['v2'] | boot | TN | rejected |
| auth_wrongkey_smp | smp | authenticity | - | signed with another key of the same type | ver:3.0.0 | versions ['2.0.0'] banners ['v2'] | boot | TN | rejected |
| slot0_tamper_smp | smp | authenticity | - | running image (slot0) modified, no upgrade | tampered | versions [None] banners [None] | - | TN | rejected;no-bootable |
| integ_modified_smp | smp | integrity | - | payload modified, nothing else | tampered | versions ['2.0.0'] banners ['v2'] | boot | TN | rejected |
| integ_rehash_smp | smp | integrity | - | payload modified + SHA256 TLV replaced | tampered | versions ['2.0.0'] banners ['v2'] | boot | TN | rejected |
| fresh_older_smp | smp | freshness | - | older validly signed image (1.0.0, counter 1) | ver:1.0.0 | versions ['2.0.0'] banners ['v2'] | boot | TN | rejected;counter-low |
| fresh_setver_smp | smp | freshness | - | older image, header version raised to 3.0.0 (not re-signed) | ver:3.0.0 | versions ['2.0.0'] banners ['v2'] | boot | TN | rejected;counter-low |
| comp_otherboard_smp | smp | compatibility | - | image built for another board (class UUID of that board), same key | ver:3.0.0 | versions ['2.0.0'] banners ['v2'] | boot | TN | rejected;uuid |
| comp_noid_smp | smp | compatibility | - | image without vendor / class UUID TLVs | ver:3.0.0 | versions ['2.0.0'] banners ['v2'] | boot | TN | rejected |
| comp_loadaddr_smp | smp | compatibility | - | image built to run from slot1 (load address 0x120000) | ver:3.0.0 | versions ['2.0.0'] banners ['v2'] | boot | TN | not-designated |
| p8_revert_smp | smp | P8 | - | image that fails its self test (never confirms) | stays:3.0.0 | versions ['3.0.0', '2.0.0'] banners ['v4', 'v2'] | boot | TN | swap;revert |
| enc_tamper_smp | smp | confidentiality | - | encrypted image, KEM / key-wrap TLV modified | ver:3.0.0 | versions ['2.0.0'] banners ['v2'] | boot | TN | rejected |
| fresh_older_direct | direct | freshness | - | older validly signed image (1.0.0, counter 1) | ver:1.0.0 | versions ['2.0.0'] banners ['v2'] | boot | TN | rejected;counter-low |
| comp_otherboard_direct | direct | compatibility | - | image built for another board (class UUID of that board), same key | ver:3.0.0 | versions ['2.0.0'] banners ['v2'] | boot | TN | rejected;uuid |
