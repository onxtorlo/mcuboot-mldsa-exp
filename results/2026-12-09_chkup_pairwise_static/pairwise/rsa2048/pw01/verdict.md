# ChkUp full-chain verdict — fota_v2_secure_pw01_callgraph + boot_rsa2048_secure_all_chkup_pw01_callgraph

| property | chain verdict | agent stage | boot stage | procedures |
|---|---|---|---|---|
| authenticity | ok | missing | ok | bootutil_rsa_public -> mbedtls_rsa_public |
| integrity | ok | improper | ok | img_mgmt_upload -> flash_img_check; bootutil_sha_finish -> mbedtls_sha256_finish |
| freshness | improper (agent pre-check only: unauthenticated data before the reset; the bootloader does not check) | ok | missing | check_header -> vercmp; check_tlvs -> running_security_counter; img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade] |
| compatibility | improper (agent pre-check only: unauthenticated data before the reset; the bootloader does not check) | ok | missing | check_tlvs -> memcmp |
| P5_unsigned_field_use | improper (unprotected TLVs not restricted: boot_save_boot_status) | - | - | - |
| P6_rollback_value_protection | n/a (no freshness check) | - | - | - |
| P7_client_gated_check | ok (client-gated check present, an unconditional agent check covers the property) | - | - | img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade] |
| P8_agent_boot_consistency | improper (agent can confirm slot1 without a test boot (no revert); agent can erase a pending slot) | - | - | - |

## Alerts

- freshness: improper (agent pre-check only: unauthenticated data before the reset; the bootloader does not check)
- compatibility: improper (agent pre-check only: unauthenticated data before the reset; the bootloader does not check)
- P5: improper (unprotected TLVs not restricted: boot_save_boot_status)
- P8: improper (agent can confirm slot1 without a test boot (no revert); agent can erase a pending slot)
