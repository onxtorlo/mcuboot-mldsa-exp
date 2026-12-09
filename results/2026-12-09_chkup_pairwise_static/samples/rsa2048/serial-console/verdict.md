# ChkUp full-chain verdict — smpsvr_serial-console_callgraph + boot_rsa2048_sample_boot_mode_offset_callgraph

| property | chain verdict | agent stage | boot stage | procedures |
|---|---|---|---|---|
| authenticity | ok | missing | ok | bootutil_rsa_public -> mbedtls_rsa_public |
| integrity | ok | missing | ok | bootutil_sha_finish -> mbedtls_sha256_finish |
| freshness | improper (only the agent checks, and only if the client asks) | client-gated | missing | img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade] |
| compatibility | missing | missing | missing | - |
| P5_unsigned_field_use | ok | - | - | - |
| P6_rollback_value_protection | n/a (no freshness check) | - | - | - |
| P7_client_gated_check | improper (a check runs only when a request field asks for it) | - | - | img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade] |
| P8_agent_boot_consistency | improper (agent can confirm slot1 without a test boot (no revert); agent can erase a pending slot) | - | - | - |

## Alerts

- freshness: improper (only the agent checks, and only if the client asks)
- compatibility: missing
- P7: improper (a check runs only when a request field asks for it)
- P8: improper (agent can confirm slot1 without a test boot (no revert); agent can erase a pending slot)
