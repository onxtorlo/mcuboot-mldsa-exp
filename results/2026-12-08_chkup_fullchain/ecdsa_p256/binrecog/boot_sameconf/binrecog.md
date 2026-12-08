# Stripped-image recognition — boot_ecdsa_p256_secure_all_secure_hwdgp

corpus: /home/onxtorlo/secureboot/build/boot_ecdsa_p256_secure_all_secure_hwdgp_nucleo_f429zi/zephyr/zephyr.elf

| target | corpus | target_functions | corpus_functions_found | evaluated | top1_feature | top5_feature | dfg_confirmed_correct | dfg_confirmed_wrong | seconds_load | seconds_total |
|---|---|---|---|---|---|---|---|---|---|---|
| /home/onxtorlo/secureboot/build/boot_ecdsa_p256_secure_all_secure_hwdgp/zephyr/zephyr.elf | /home/onxtorlo/secureboot/build/boot_ecdsa_p256_secure_all_secure_hwdgp_nucleo_f429zi/zephyr/zephyr.elf | 443 | 18 | 18 | 17 | 18 | 17 | 1 | 5.0 | 5.7 |

| function | in target | top-1 (features) | in top-5 | DFG-isomorphic pick | correct |
|---|---|---|---|---|---|
| tc_sha256_init | True | True | True | tc_sha256_init | True |
| tc_sha256_update | True | True | True | tc_sha256_update | True |
| tc_sha256_final | True | True | True | tc_sha256_final | True |
| mbedtls_sha256_finish | False | (not in corpus build) | - | - | - |
| psa_hash_finish | False | (not in corpus build) | - | - | - |
| mcuboot_mldsa_verify | False | (not in corpus build) | - | - | - |
| uECC_verify | True | True | True | uECC_verify | True |
| ED25519_verify | False | (not in corpus build) | - | - | - |
| mbedtls_rsa_public | False | (not in corpus build) | - | - | - |
| bootutil_verify_sig | True | True | True | bootutil_verify_sig | True |
| bootutil_img_validate | True | True | True | bootutil_img_validate | True |
| bootutil_img_hash | True | True | True | bootutil_img_hash | True |
| bootutil_find_key | True | True | True | bootutil_find_key | True |
| bootutil_get_img_security_cnt | True | True | True | bootutil_get_img_security_cnt | True |
| boot_nv_security_counter_get | True | True | True | boot_nv_security_counter_get | True |
| boot_uuid_vid_match | True | True | True | boot_uuid_vid_match | True |
| boot_uuid_cid_match | True | False | True | boot_uuid_vid_match | False |
| boot_read_swap_state | True | True | True | boot_read_swap_state | True |
| bootutil_tlv_iter_begin | True | True | True | bootutil_tlv_iter_begin | True |
| bootutil_tlv_iter_next | True | True | True | bootutil_tlv_iter_next | True |
| bootutil_tlv_iter_is_prot | True | True | True | bootutil_tlv_iter_is_prot | True |
| boot_decrypt_key | True | True | True | boot_decrypt_key | True |
| boot_save_boot_status | True | True | True | boot_save_boot_status | True |
