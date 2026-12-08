# ChkUp full-chain verdict — fota_v2_secure_callgraph + boot_mldsa44_secure_all_callgraph

| property | chain verdict | agent stage | boot stage | procedures |
|---|---|---|---|---|
| authenticity | ok | missing | ok | bootutil_hmac_sha256_finish -> tc_hmac_final; bootutil_verify_sig -> mcuboot_mldsa_verify |
| integrity | ok | improper | ok | img_mgmt_upload -> flash_img_check; bootutil_sha_finish -> tc_sha256_final |
| freshness | improper (agent pre-check only: unauthenticated data before the reset; the bootloader does not check) | ok | missing | check_header -> vercmp; check_tlvs -> running_security_counter; img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade] |
| compatibility | ok | ok | ok | check_tlvs -> memcmp; bootutil_img_validate -> boot_uuid_cid_match; bootutil_img_validate -> boot_uuid_vid_match |
| P5_unsigned_field_use | improper (unprotected TLVs not restricted: boot_save_boot_status) | - | - | - |
| P6_rollback_value_protection | n/a (no freshness check) | - | - | - |
| P7_client_gated_check | ok (client-gated check present, an unconditional agent check covers the property) | - | - | img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade] |
| P8_agent_boot_consistency | ok | - | - | - |

## Alerts

- freshness: improper (agent pre-check only: unauthenticated data before the reset; the bootloader does not check)
- P5: improper (unprotected TLVs not restricted: boot_save_boot_status)
