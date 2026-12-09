# ChkUp full-chain verdict — fota_v2_secure_pw07_callgraph + boot_rsa2048_secure_all_chkup_pw07_callgraph

| property | chain verdict | agent stage | boot stage | procedures |
|---|---|---|---|---|
| authenticity | partial (upgrade only; primary slot not re-validated at boot) | missing | ok | bootutil_rsa_public -> mbedtls_rsa_public |
| integrity | partial (upgrade only; primary slot not re-validated at boot) | improper | ok | img_mgmt_upload -> flash_img_check; bootutil_sha_finish -> mbedtls_sha256_finish |
| freshness | ok | ok | ok | check_header -> vercmp; check_tlvs -> running_security_counter; img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade]; boot_save_shared_data -> boot_nv_security_counter_get; boot_update_security_counter -> bootutil_get_img_security_cnt; bootutil_img_validate -> boot_nv_security_counter_get |
| compatibility | ok | ok | ok | check_tlvs -> memcmp; bootutil_img_validate -> boot_uuid_cid_match |
| P5_unsigned_field_use | ok | - | - | - |
| P6_rollback_value_protection | partial (bootloader accepts an equal counter; the agent rejects versions that are not newer, but only on the update channel) | - | - | NV counter (storage partition, nv_counter_flash.c); SEC_CNT TLV, protected area only |
| P7_client_gated_check | ok (client-gated check present, an unconditional agent check covers the property) | - | - | img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade] |
| P8_agent_boot_consistency | improper (update mode: agent SWAP_SCRATCH vs bootloader OVERWRITE_ONLY; agent can erase a pending slot; bootloader cannot revert a failed update (overwrite-only: a test image is final)) | - | - | - |

## Alerts

- authenticity: partial (upgrade only; primary slot not re-validated at boot)
- integrity: partial (upgrade only; primary slot not re-validated at boot)
- P6: partial (bootloader accepts an equal counter; the agent rejects versions that are not newer, but only on the update channel)
- P8: improper (update mode: agent SWAP_SCRATCH vs bootloader OVERWRITE_ONLY; agent can erase a pending slot; bootloader cannot revert a failed update (overwrite-only: a test image is final))
