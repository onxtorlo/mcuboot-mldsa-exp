# ChkUp full-chain verdict — fota_v2_secure_pw23_callgraph + boot_mldsa44_secure_all_chkup_pw23_callgraph

| property | chain verdict | agent stage | boot stage | procedures |
|---|---|---|---|---|
| authenticity | ok | missing | ok | bootutil_hmac_sha256_finish -> tc_hmac_final; bootutil_verify_sig -> mcuboot_mldsa_verify |
| integrity | ok | improper | ok | img_mgmt_upload -> flash_img_check; bootutil_sha_finish -> tc_sha256_final |
| freshness | improper (only the agent checks, and only if the client asks) | client-gated | missing | img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade] |
| compatibility | ok | missing | ok | bootutil_img_validate -> boot_uuid_vid_match |
| P5_unsigned_field_use | improper (unprotected TLVs not restricted: bootutil_img_validate) | - | - | - |
| P6_rollback_value_protection | n/a (no freshness check) | - | - | - |
| P7_client_gated_check | improper (a check runs only when a request field asks for it) | - | - | img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade] |
| P8_agent_boot_consistency | improper (agent can confirm slot1 without a test boot (no revert)) | - | - | - |

## Alerts

- freshness: improper (only the agent checks, and only if the client asks)
- P5: improper (unprotected TLVs not restricted: bootutil_img_validate)
- P7: improper (a check runs only when a request field asks for it)
- P8: improper (agent can confirm slot1 without a test boot (no revert))
