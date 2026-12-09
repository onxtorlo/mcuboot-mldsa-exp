# ChkUp full-chain verdict — fota_v2_secure_pw02_callgraph + boot_mldsa44_secure_all_chkup_pw02_callgraph

| property | chain verdict | agent stage | boot stage | procedures |
|---|---|---|---|---|
| authenticity | partial (upgrade only; primary slot not re-validated at boot) | missing | ok | bootutil_hmac_sha256_finish -> tc_hmac_final; bootutil_verify_sig -> mcuboot_mldsa_verify |
| integrity | partial (upgrade only; primary slot not re-validated at boot) | improper | ok | img_mgmt_upload -> flash_img_check; bootutil_sha_finish -> tc_sha256_final |
| freshness | ok | client-gated | ok | img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade]; check_downgrade_prevention -> boot_compare_version |
| compatibility | ok | missing | ok | bootutil_img_validate -> boot_uuid_vid_match |
| P5_unsigned_field_use | improper (unprotected TLVs not restricted: bootutil_img_validate) | - | - | - |
| P6_rollback_value_protection | ok | - | - | image header ih_ver (signed) |
| P7_client_gated_check | improper (a check runs only when a request field asks for it) | - | - | img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade] |
| P8_agent_boot_consistency | improper (update mode: agent SWAP_SCRATCH vs bootloader SWAP_USING_MOVE; agent can erase a pending slot) | - | - | - |

## Alerts

- authenticity: partial (upgrade only; primary slot not re-validated at boot)
- integrity: partial (upgrade only; primary slot not re-validated at boot)
- P5: improper (unprotected TLVs not restricted: bootutil_img_validate)
- P7: improper (a check runs only when a request field asks for it)
- P8: improper (update mode: agent SWAP_SCRATCH vs bootloader SWAP_USING_MOVE; agent can erase a pending slot)
