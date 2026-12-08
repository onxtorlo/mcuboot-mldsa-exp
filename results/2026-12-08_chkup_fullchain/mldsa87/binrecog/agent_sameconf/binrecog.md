# Stripped-image recognition — fota_v2_secure

corpus: /home/onxtorlo/secureboot/build/fota_other_secure_nucleo_f429zi/zephyr/zephyr.elf

| target | corpus | target_functions | corpus_functions_found | evaluated | top1_feature | top5_feature | dfg_confirmed_correct | dfg_confirmed_wrong | seconds_load | seconds_total |
|---|---|---|---|---|---|---|---|---|---|---|
| /home/onxtorlo/secureboot/build/fota_v2_secure/zephyr/zephyr.elf | /home/onxtorlo/secureboot/build/fota_other_secure_nucleo_f429zi/zephyr/zephyr.elf | 506 | 12 | 12 | 12 | 12 | 12 | 0 | 5.3 | 5.5 |

| function | in target | top-1 (features) | in top-5 | DFG-isomorphic pick | correct |
|---|---|---|---|---|---|
| img_mgmt_upload | True | True | True | img_mgmt_upload | True |
| img_mgmt_upload_inspect | True | True | True | img_mgmt_upload_inspect | True |
| img_mgmt_vercmp | True | True | True | img_mgmt_vercmp | True |
| img_mgmt_state_write | True | True | True | img_mgmt_state_write | True |
| flash_img_check | True | True | True | flash_img_check | True |
| flash_img_buffered_write | True | True | True | flash_img_buffered_write | True |
| running_security_counter | True | True | True | running_security_counter | True |
| upload_check | True | True | True | upload_check | True |
| boot_set_next | True | True | True | boot_set_next | True |
| boot_write_img_confirmed | True | True | True | boot_write_img_confirmed | True |
| os_mgmt_reset | True | True | True | os_mgmt_reset | True |
| sys_reboot | True | True | True | sys_reboot | True |
