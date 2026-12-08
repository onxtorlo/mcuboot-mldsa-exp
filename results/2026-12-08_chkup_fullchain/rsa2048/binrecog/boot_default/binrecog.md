# Stripped-image recognition — boot_rsa2048_secure_all_secure_hwdgp

corpus: /home/onxtorlo/secureboot/build/boot_rsa2048/zephyr/zephyr.elf

| target | corpus | target_functions | corpus_functions_found | evaluated | top1_feature | top5_feature | dfg_confirmed_correct | dfg_confirmed_wrong | seconds_load | seconds_total |
|---|---|---|---|---|---|---|---|---|---|---|
| /home/onxtorlo/secureboot/build/boot_rsa2048_secure_all_secure_hwdgp/zephyr/zephyr.elf | /home/onxtorlo/secureboot/build/boot_rsa2048/zephyr/zephyr.elf | 515 | 10 | 10 | 5 | 7 | 0 | 0 | 4.9 | 5.0 |

| function | in target | top-1 (features) | in top-5 | DFG-isomorphic pick | correct |
|---|---|---|---|---|---|
| tc_sha256_init | False | (not in corpus build) | - | - | - |
| tc_sha256_update | False | (not in corpus build) | - | - | - |
| tc_sha256_final | False | (not in corpus build) | - | - | - |
| mbedtls_sha256_finish | True | True | True | - | False |
| psa_hash_finish | False | (not in corpus build) | - | - | - |
| mcuboot_mldsa_verify | False | (not in corpus build) | - | - | - |
| uECC_verify | False | (not in corpus build) | - | - | - |
| ED25519_verify | False | (not in corpus build) | - | - | - |
| mbedtls_rsa_public | True | True | True | - | False |
| bootutil_verify_sig | True | False | False | - | False |
| bootutil_img_validate | True | False | False | - | False |
| bootutil_img_hash | True | False | False | - | False |
| bootutil_find_key | True | True | True | - | False |
| bootutil_get_img_security_cnt | True | (not in corpus build) | - | - | - |
| boot_nv_security_counter_get | True | (not in corpus build) | - | - | - |
| boot_uuid_vid_match | True | (not in corpus build) | - | - | - |
| boot_uuid_cid_match | True | (not in corpus build) | - | - | - |
| boot_read_swap_state | True | True | True | - | False |
| bootutil_tlv_iter_begin | True | False | True | - | False |
| bootutil_tlv_iter_next | True | True | True | - | False |
| bootutil_tlv_iter_is_prot | True | False | True | - | False |
| boot_decrypt_key | True | (not in corpus build) | - | - | - |
| boot_save_boot_status | True | (not in corpus build) | - | - | - |
