# ChkUp full-chain verdict — fota_v2_secure_pw16_callgraph + boot_mldsa44_secure_all_chkup_pw16_callgraph

| property | chain verdict | agent stage | boot stage | procedures |
|---|---|---|---|---|
| authenticity | partial (upgrade only; primary slot not re-validated at boot) | missing | ok | bootutil_hmac_sha256_finish -> tc_hmac_final; bootutil_verify_sig -> mcuboot_mldsa_verify |
| integrity | partial (upgrade only; primary slot not re-validated at boot) | improper | ok | img_mgmt_upload -> flash_img_check; bootutil_sha_finish -> tc_sha256_final |
| freshness | ok | client-gated | ok | img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade]; boot_validate_slot -> boot_compare_version |
| compatibility | ok | missing | ok | bootutil_img_validate -> boot_uuid_cid_match; bootutil_img_validate -> boot_uuid_vid_match |
| P5_unsigned_field_use | ok | - | - | - |
| P6_rollback_value_protection | ok | - | - | image header ih_ver (signed) |
| P7_client_gated_check | improper (a check runs only when a request field asks for it) | - | - | img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade] |
| P8_agent_boot_consistency | improper (agent can confirm slot1 without a test boot (no revert); agent can erase a pending slot; bootloader cannot revert a failed update (overwrite-only: a test image is final)) | - | - | - |

## Alerts

- authenticity: partial (upgrade only; primary slot not re-validated at boot)
- integrity: partial (upgrade only; primary slot not re-validated at boot)
- P7: improper (a check runs only when a request field asks for it)
- P8: improper (agent can confirm slot1 without a test boot (no revert); agent can erase a pending slot; bootloader cannot revert a failed update (overwrite-only: a test image is final))
