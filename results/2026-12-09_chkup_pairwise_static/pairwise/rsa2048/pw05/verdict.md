# ChkUp full-chain verdict — fota_v2_secure_pw05_callgraph + boot_rsa2048_secure_all_chkup_pw05_callgraph

| property | chain verdict | agent stage | boot stage | procedures |
|---|---|---|---|---|
| authenticity | ok | missing | ok | bootutil_rsa_public -> mbedtls_rsa_public |
| integrity | ok | improper | ok | img_mgmt_upload -> flash_img_check; bootutil_sha_finish -> mbedtls_sha256_finish |
| freshness | ok | client-gated | ok | img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade]; check_downgrade_prevention -> bootutil_get_img_security_cnt |
| compatibility | ok | missing | ok | bootutil_img_validate -> boot_uuid_cid_match; bootutil_img_validate -> boot_uuid_vid_match |
| P5_unsigned_field_use | improper (unprotected TLVs not restricted: boot_save_boot_status) | - | - | - |
| P6_rollback_value_protection | improper (equal security counter accepted: older image with the same counter installs) | - | - | SEC_CNT TLV, protected area only |
| P7_client_gated_check | improper (a check runs only when a request field asks for it) | - | - | img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade] |
| P8_agent_boot_consistency | improper (update mode: agent SWAP_SCRATCH vs bootloader SWAP_USING_MOVE; agent can confirm slot1 without a test boot (no revert)) | - | - | - |

## Alerts

- P5: improper (unprotected TLVs not restricted: boot_save_boot_status)
- P6: improper (equal security counter accepted: older image with the same counter installs)
- P7: improper (a check runs only when a request field asks for it)
- P8: improper (update mode: agent SWAP_SCRATCH vs bootloader SWAP_USING_MOVE; agent can confirm slot1 without a test boot (no revert))
