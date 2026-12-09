# Static ChkUp over pairwise configurations and Zephyr samples

## Pairwise: static verdict = expected verdict

| signature | 진위 | 무결성 | 최신성 | 호환성 | P5 | P6 | P7 | P8 | all |
|---|---|---|---|---|---|---|---|---|---|
| ecdsa_p256 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 288/288 (100.0%) |
| ed25519 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 288/288 (100.0%) |
| mldsa44 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 288/288 (100.0%) |
| rsa2048 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 288/288 (100.0%) |

analyses missing: 0; UFG incomplete: 0

## Mismatches, grouped

| property | expected | got | count | where (sig:config) |
|---|---|---|---|---|

## Pairwise: verdict counts (all signatures)

| property | verdicts |
|---|---|
| 진위 | ok 108, partial 36 |
| 무결성 | ok 108, partial 36 |
| 최신성 | improper 16, ok 128 |
| 호환성 | improper 8, missing 28, ok 108 |
| P5 | improper 128, ok 16 |
| P6 | improper 72, n/a 16, ok 32, partial 24 |
| P7 | improper 108, ok 36 |
| P8 | improper 140, ok 4 |

## Zephyr smp_svr samples: static verdicts

| signature | scenario | UFG | self-confirm | 진위 | 무결성 | 최신성 | 호환성 | P5 | P6 | P7 | P8 | alerts |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ecdsa_p256 | direct_xip_withrevert | ok | no | ok | ok | ok | missing | ok | ok | ok | improper | 2 |
| ecdsa_p256 | fs | ok | no | ok | ok | improper | missing | ok | n/a | improper | improper | 4 |
| ecdsa_p256 | raw-serial.fs | ok | no | ok | ok | improper | missing | ok | n/a | improper | improper | 4 |
| ecdsa_p256 | serial | ok | no | ok | ok | improper | missing | ok | n/a | improper | improper | 4 |
| ecdsa_p256 | serial-console | ok | no | ok | ok | improper | missing | ok | n/a | improper | improper | 4 |
| ecdsa_p256 | shell | ok | no | ok | ok | improper | missing | ok | n/a | improper | improper | 4 |
| ecdsa_p256 | shell_mgmt | ok | no | ok | ok | improper | missing | ok | n/a | improper | improper | 4 |
| ed25519 | direct_xip_withrevert | ok | no | ok | ok | ok | missing | ok | ok | ok | improper | 2 |
| ed25519 | fs | ok | no | ok | ok | improper | missing | ok | n/a | improper | improper | 4 |
| ed25519 | raw-serial.fs | ok | no | ok | ok | improper | missing | ok | n/a | improper | improper | 4 |
| ed25519 | serial | ok | no | ok | ok | improper | missing | ok | n/a | improper | improper | 4 |
| ed25519 | serial-console | ok | no | ok | ok | improper | missing | ok | n/a | improper | improper | 4 |
| ed25519 | shell | ok | no | ok | ok | improper | missing | ok | n/a | improper | improper | 4 |
| ed25519 | shell_mgmt | ok | no | ok | ok | improper | missing | ok | n/a | improper | improper | 4 |
| mldsa44 | direct_xip_withrevert | ok | no | ok | ok | ok | missing | ok | ok | ok | improper | 2 |
| mldsa44 | fs | ok | no | ok | ok | improper | missing | ok | n/a | improper | improper | 4 |
| mldsa44 | raw-serial.fs | ok | no | ok | ok | improper | missing | ok | n/a | improper | improper | 4 |
| mldsa44 | serial | ok | no | ok | ok | improper | missing | ok | n/a | improper | improper | 4 |
| mldsa44 | serial-console | ok | no | ok | ok | improper | missing | ok | n/a | improper | improper | 4 |
| mldsa44 | shell | ok | no | ok | ok | improper | missing | ok | n/a | improper | improper | 4 |
| mldsa44 | shell_mgmt | ok | no | ok | ok | improper | missing | ok | n/a | improper | improper | 4 |
| rsa2048 | direct_xip_withrevert | ok | no | ok | ok | ok | missing | ok | ok | ok | improper | 2 |
| rsa2048 | fs | ok | no | ok | ok | improper | missing | ok | n/a | improper | improper | 4 |
| rsa2048 | raw-serial.fs | ok | no | ok | ok | improper | missing | ok | n/a | improper | improper | 4 |
| rsa2048 | serial | ok | no | ok | ok | improper | missing | ok | n/a | improper | improper | 4 |
| rsa2048 | serial-console | ok | no | ok | ok | improper | missing | ok | n/a | improper | improper | 4 |
| rsa2048 | shell | ok | no | ok | ok | improper | missing | ok | n/a | improper | improper | 4 |
| rsa2048 | shell_mgmt | ok | no | ok | ok | improper | missing | ok | n/a | improper | improper | 4 |
