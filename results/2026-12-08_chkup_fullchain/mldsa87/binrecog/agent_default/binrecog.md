# Stripped-image recognition — fota_v2_secure

corpus: /home/onxtorlo/secureboot/build/fota_v2_stock/zephyr/zephyr.elf

| target | corpus | target_functions | corpus_functions_found | evaluated | top1_feature | top5_feature | dfg_confirmed_correct | dfg_confirmed_wrong | seconds_load | seconds_total |
|---|---|---|---|---|---|---|---|---|---|---|
| /home/onxtorlo/secureboot/build/fota_v2_secure/zephyr/zephyr.elf | /home/onxtorlo/secureboot/build/fota_v2_stock/zephyr/zephyr.elf | 506 | 9 | 9 | 4 | 6 | 0 | 0 | 5.2 | 5.4 |

| function | in target | top-1 (features) | in top-5 | DFG-isomorphic pick | correct |
|---|---|---|---|---|---|
| img_mgmt_upload | True | False | True | - | False |
| img_mgmt_upload_inspect | True | True | True | - | False |
| img_mgmt_vercmp | True | False | True | - | False |
| img_mgmt_state_write | True | True | True | - | False |
| flash_img_check | True | (not in corpus build) | - | - | - |
| flash_img_buffered_write | True | False | False | - | False |
| running_security_counter | True | (not in corpus build) | - | - | - |
| upload_check | True | (not in corpus build) | - | - | - |
| boot_set_next | True | True | True | - | False |
| boot_write_img_confirmed | True | False | False | - | False |
| os_mgmt_reset | True | False | False | - | False |
| sys_reboot | True | True | True | - | False |
