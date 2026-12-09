# ChkUp full-chain verdict — fota_v2_secure_pw33_callgraph + boot_mldsa44_secure_all_chkup_pw33_callgraph

| property | chain verdict | agent stage | boot stage | procedures |
|---|---|---|---|---|
| authenticity | ok | missing | ok | bootutil_hmac_sha256_finish -> tc_hmac_final; bootutil_verify_sig -> mcuboot_mldsa_verify |
| integrity | ok | improper | ok | img_mgmt_upload -> flash_img_check; bootutil_sha_finish -> tc_sha256_final |
| freshness | ok | client-gated | ok | img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade]; boot_save_shared_data -> boot_nv_security_counter_get; boot_update_security_counter -> bootutil_get_img_security_cnt; bootutil_img_validate -> boot_nv_security_counter_get |
| compatibility | ok | missing | ok | bootutil_img_validate -> boot_uuid_cid_match; bootutil_img_validate -> boot_uuid_vid_match |
| P5_unsigned_field_use | improper (unprotected TLVs not restricted: bootutil_img_validate) | - | - | - |
| P6_rollback_value_protection | improper (equal security counter accepted: older image with the same counter installs) | - | - | NV counter (storage partition, nv_counter_flash.c); SEC_CNT TLV, protected area only |
| P7_client_gated_check | improper (a check runs only when a request field asks for it) | - | - | img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade] |
| P8_agent_boot_consistency | improper (agent can confirm slot1 without a test boot (no revert); bootloader cannot revert a failed update (overwrite-only: a test image is final)) | - | - | - |

## Alerts

- P5: improper (unprotected TLVs not restricted: bootutil_img_validate)
- P6: improper (equal security counter accepted: older image with the same counter installs)
- P7: improper (a check runs only when a request field asks for it)
- P8: improper (agent can confirm slot1 without a test boot (no revert); bootloader cannot revert a failed update (overwrite-only: a test image is final))
