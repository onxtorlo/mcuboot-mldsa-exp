# ChkUp full-chain verdict — fota_v2_secure_callgraph + boot_mldsa44_secure_all_secure_hwdgp_chkup_nouuid_callgraph

| property | chain verdict | agent stage | boot stage | procedures |
|---|---|---|---|---|
| authenticity | ok | missing | ok | bootutil_hmac_sha256_finish -> tc_hmac_final; bootutil_verify_sig -> mcuboot_mldsa_verify |
| integrity | ok | improper | ok | img_mgmt_upload -> flash_img_check; bootutil_sha_finish -> tc_sha256_final |
| freshness | ok | ok | ok | check_header -> vercmp; check_tlvs -> running_security_counter; img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade]; boot_save_shared_data -> boot_nv_security_counter_get; boot_update_security_counter -> bootutil_get_img_security_cnt; bootutil_img_validate -> boot_nv_security_counter_get |
| compatibility | improper (agent pre-check only: unauthenticated data before the reset; the bootloader does not check) | ok | missing | check_tlvs -> memcmp |
| P5_unsigned_field_use | improper (unprotected TLVs not restricted: boot_save_boot_status) | - | - | - |
| P6_rollback_value_protection | partial (bootloader accepts an equal counter; the agent rejects versions that are not newer, but only on the update channel) | - | - | NV counter (storage partition, nv_counter_flash.c); SEC_CNT TLV, protected area only |
| P7_client_gated_check | ok (client-gated check present, an unconditional agent check covers the property) | - | - | img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade] |
| P8_agent_boot_consistency | ok | - | - | - |

## Alerts

- compatibility: improper (agent pre-check only: unauthenticated data before the reset; the bootloader does not check)
- P5: improper (unprotected TLVs not restricted: boot_save_boot_status)
- P6: partial (bootloader accepts an equal counter; the agent rejects versions that are not newer, but only on the update channel)
