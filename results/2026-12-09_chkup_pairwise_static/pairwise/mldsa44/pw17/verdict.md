# ChkUp full-chain verdict — fota_v2_secure_pw17_callgraph + boot_mldsa44_secure_all_chkup_pw17_callgraph

| property | chain verdict | agent stage | boot stage | procedures |
|---|---|---|---|---|
| authenticity | ok | missing | ok | bootutil_hmac_sha256_finish -> tc_hmac_final; bootutil_verify_sig -> mcuboot_mldsa_verify |
| integrity | ok | improper | ok | img_mgmt_upload -> flash_img_check; bootutil_sha_finish -> tc_sha256_final |
| freshness | ok | ok | ok | check_header -> vercmp; check_tlvs -> running_security_counter; img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade]; boot_validate_slot -> boot_compare_version |
| compatibility | ok | ok | ok | check_tlvs -> memcmp; bootutil_img_validate -> boot_uuid_cid_match; bootutil_img_validate -> boot_uuid_vid_match |
| P5_unsigned_field_use | improper (unprotected TLVs not restricted: boot_save_boot_status) | - | - | - |
| P6_rollback_value_protection | ok | - | - | image header ih_ver (signed) |
| P7_client_gated_check | ok (client-gated check present, an unconditional agent check covers the property) | - | - | img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade] |
| P8_agent_boot_consistency | improper (agent can confirm slot1 without a test boot (no revert); bootloader cannot revert a failed update (overwrite-only: a test image is final)) | - | - | - |

## Alerts

- P5: improper (unprotected TLVs not restricted: boot_save_boot_status)
- P8: improper (agent can confirm slot1 without a test boot (no revert); bootloader cannot revert a failed update (overwrite-only: a test image is final))
