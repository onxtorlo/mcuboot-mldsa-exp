# ChkUp full-chain verdict — smpsvr_direct_xip_withrevert_callgraph + boot_rsa2048_sample_boot_mode_dxip_revert_callgraph

| property | chain verdict | agent stage | boot stage | procedures |
|---|---|---|---|---|
| authenticity | ok | missing | ok | bootutil_rsa_public -> mbedtls_rsa_public |
| integrity | ok | missing | ok | bootutil_sha_finish -> mbedtls_sha256_finish |
| freshness | ok | ok | ok | img_mgmt_get_next_boot_slot -> img_mgmt_vercmp; img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade]; find_slot_with_highest_version -> boot_compare_version |
| compatibility | missing | missing | missing | - |
| P5_unsigned_field_use | ok | - | - | - |
| P6_rollback_value_protection | ok | - | - | image header ih_ver (signed) |
| P7_client_gated_check | ok (client-gated check present, an unconditional agent check covers the property) | - | - | img_mgmt_upload_inspect -> img_mgmt_vercmp [if req->upgrade] |
| P8_agent_boot_consistency | improper (agent can confirm slot1 without a test boot (no revert); agent can erase a pending slot) | - | - | - |

## Alerts

- compatibility: missing
- P8: improper (agent can confirm slot1 without a test boot (no revert); agent can erase a pending slot)
