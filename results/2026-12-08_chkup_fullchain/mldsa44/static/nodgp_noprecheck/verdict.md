# ChkUp full-chain verdict — fota_v2_secure_noprecheck_callgraph + boot_mldsa44_secure_all_callgraph

| property | chain verdict | agent stage | boot stage | procedures |
|---|---|---|---|---|
| authenticity | ok | missing | ok | bootutil_hmac_sha256_finish -> tc_hmac_final; bootutil_verify_sig -> mcuboot_mldsa_verify |
| integrity | ok | improper | ok | img_mgmt_upload -> flash_img_check; bootutil_sha_finish -> tc_sha256_final |
| freshness | improper (only the agent checks, and only if the client asks) | client-gated | missing | img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade] |
| compatibility | ok | missing | ok | bootutil_img_validate -> boot_uuid_cid_match; bootutil_img_validate -> boot_uuid_vid_match |
| P5_unsigned_field_use | improper (unprotected TLVs not restricted: boot_save_boot_status) | - | - | - |
| P6_rollback_value_protection | n/a (no freshness check) | - | - | - |
| P7_client_gated_check | improper (a check runs only when a request field asks for it) | - | - | img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade] |
| P8_agent_boot_consistency | ok | - | - | - |

## Alerts

- freshness: improper (only the agent checks, and only if the client asks)
- P5: improper (unprotected TLVs not restricted: boot_save_boot_status)
- P7: improper (a check runs only when a request field asks for it)
