# ChkUp full-chain verdict — fota_v2_secure_pw15_callgraph + boot_mldsa44_secure_all_chkup_pw15_callgraph

| property | chain verdict | agent stage | boot stage | procedures |
|---|---|---|---|---|
| authenticity | ok | missing | ok | bootutil_hmac_sha256_finish -> tc_hmac_final; bootutil_verify_sig -> mcuboot_mldsa_verify |
| integrity | ok | improper | ok | img_mgmt_upload -> flash_img_check; bootutil_sha_finish -> tc_sha256_final |
| freshness | ok | ok | ok | check_header -> vercmp; check_tlvs -> running_security_counter; img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade]; check_downgrade_prevention -> bootutil_get_img_security_cnt |
| compatibility | improper (agent pre-check only: unauthenticated data before the reset; the bootloader does not check) | ok | missing | check_tlvs -> memcmp |
| P5_unsigned_field_use | improper (unprotected TLVs not restricted: boot_save_boot_status, bootutil_img_validate) | - | - | - |
| P6_rollback_value_protection | partial (bootloader accepts an equal counter; the agent rejects versions that are not newer, but only on the update channel) | - | - | SEC_CNT TLV, protected area only |
| P7_client_gated_check | ok (client-gated check present, an unconditional agent check covers the property) | - | - | img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade] |
| P8_agent_boot_consistency | improper (update mode: agent SWAP_SCRATCH vs bootloader SWAP_USING_MOVE; agent can erase a pending slot) | - | - | - |

## Alerts

- compatibility: improper (agent pre-check only: unauthenticated data before the reset; the bootloader does not check)
- P5: improper (unprotected TLVs not restricted: boot_save_boot_status, bootutil_img_validate)
- P6: partial (bootloader accepts an equal counter; the agent rejects versions that are not newer, but only on the update channel)
- P8: improper (update mode: agent SWAP_SCRATCH vs bootloader SWAP_USING_MOVE; agent can erase a pending slot)
