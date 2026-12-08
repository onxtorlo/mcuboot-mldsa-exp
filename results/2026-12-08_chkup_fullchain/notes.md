# ChkUp을 업데이트 전체 과정(에이전트 → MCUboot → confirm)에 적용 — 구현 보고서

STM32F429I-DISC1 · Zephyr v4.4.2 · MCUboot v2.4.0 포크(`chkup-fullchain`) · 2026-12-08~09
수치 표는 `report.md`(자동 생성), 실행 정보는 `meta.json`, MCUboot 변경분은 `mcuboot_fork_chkup-fullchain.diff`.

## 0. 요약

- **보드에 업데이트 전체 과정을 만들었다.** 앱이 업데이트 에이전트(MCUmgr SMP over UART)가 되어 수신 → 사전검사 → slot1 기록 → test 표시 → 리셋을 하고, MCUboot가 복호·검증·스왑, 새 이미지가 자가 테스트 후 confirm한다. 6개 서명 구성 모두에서 정상 업데이트가 끝까지 동작한다(RSA는 업스트림 결함 2건 수정 후).
- **기본 꺼진 보안 옵션을 모두 켰다.** 그냥 켜지지 않는 것은 직접 구현했다: flash NV 카운터, UUID 검사, FIH 지연용 TRNG, ML-DSA용 ML-KEM 이미지 암호화. 이 과정에서 MCUboot/Zephyr 업스트림 결함 **13건**을 찾았다(U1~U13).
- **ChkUp을 MCU 체인에 맞게 확장했다.** 핸들러 테이블 기반 엔트리 탐지, 함수 포인터 해석(R1/R2), 트레일러·리셋·점프로 프로그램을 잇는 UFG, 단계별(에이전트 / 부트로더) 판정, P7(클라이언트 플래그 의존 검사)·P8(에이전트↔부트로더 불일치·롤백 불가)을 추가했다. 하이브리드 2단계(심볼 제거 이미지 인식)도 넣었다.
- **보드 검증 (6구성, 최대 14변형):** TP 99 / FP 39 / TN 229 / FN 0, baseline 이상은 modemismatch 3건뿐(의도된 P8 결과). FP 39건은 전부 P5 한 규칙(측정 부팅의 비보호 TLV 읽기)에서 나왔다. 허용 목록이 먼저 막아서이고, 허용 목록을 끄면 실제로 뚫린다(noallow TP 3). P5를 빼면 경보 정밀도는 96/96.
- **"전부 켬" 구성에도 남는 실제 약점 2개:**
  1. HW 카운터는 같은 값을 허용한다. 에이전트를 우회하면(slot1과 트레일러를 직접 기록) 같은 카운터의 구버전이 설치된다(6구성 모두 TP).
  2. 측정 부팅 기록은 허용 목록 하나에만 의존한다.
- **심볼 제거 이미지 인식:** 같은 설정·다른 보드 코퍼스로는 부트 17/18, 에이전트 12/12. 기본 설정 코퍼스로는 DFG 0이다. FIH HIGH와 카나리가 코드를 바꾸기 때문이다.

## 1. 출발점과 요구사항 해석

| 항목 | 이전 상태 | 이번 요구 | 확인한 결정 |
|---|---|---|---|
| ChkUp 적용 범위 | MCUboot 단계만(main → do_boot) | 업데이트 전체 과정 | 앱 안 업데이트 에이전트 + MCUboot + 새 이미지 confirm까지 |
| "오픈소스에서 구현됐지만 꺼진 것" | — | 보드에서 모두 활성화 | **펌웨어(MCUboot/Zephyr)의 기본 off 보안 옵션**을 보드 기본 빌드에서 전부 켬. ChkUp 도구 쪽 비활성 기능(①~⑥)은 켜지 않고 기존 구조 유지 |
| 업데이트 에이전트 | 없음(slot1을 OpenOCD로 직접 기록) | 전체 과정 | MCUmgr SMP over UART(Zephyr 표준 img_mgmt) |
| 2단계 분석 수준 | 소스 빌드(GIMPLE, 심볼 매칭) | 오픈소스 구조 기반 | 하이브리드: 소스(GIMPLE) 판정 유지 + 심볼 제거 바이너리 인식 추가 |
| 서명 범위 | ML-DSA-44/65/87 | — | ML-DSA-44/65/87 전 변형 + 기존 기본 백엔드 3종(rsa2048, ecdsa_p256, ed25519) |
| 다운그레이드 방지 | SW/HW 변형 비교 | 모두 켬(그러나 choice) | HW 방식 + flash storage 파티션 카운터 직접 구현 |
| 에이전트 업로드 훅 | — | 켬(그러나 콜백은 앱 구현) | 헤더/TLV 사전검사 구현 |
| 이미지 암호화 | — | 켬(그러나 ML-DSA용 키 교환 없음) | 기존 3종 on + ML-DSA용 ML-KEM 구현(on/off), 768/768/1024 |
| 에이전트 허용 옵션 2개(기본 y) | — | — | 둘 다 off(n), 기본값은 비교 변형으로만 |


## 2. 무엇을 만들었나 (구성 요소)

### 2.1 보드 펌웨어: "업데이트 전체 과정"이 보드 안에 존재하도록

이전에는 보드 안에 MCUboot만 있었고, 새 이미지는 PC가 OpenOCD로 slot1에 직접 썼다. ChkUp의 분석 대상(업데이트 수신 → 검증 → 기록 → 재부팅)이 보드에 없었으므로 먼저 이것을 만들었다.

| 단계 | 보드 안 코드 | ChkUp(공유기)에서의 대응 |
|---|---|---|
| 수신 | `apps/fota`: MCUmgr SMP over UART (USART1 = ST-Link VCP, 콘솔과 공유), `img_mgmt_upload` | httpd 업그레이드 CGI |
| 사전검사 | `apps/fota/src/upload_check.c` (img_mgmt 업로드 훅) | CGI 안의 checksum / 모델 / 버전 검사 |
| 기록 | `flash_img_buffered_write` → slot1 | `mtd write` |
| 설치 예약 | `img_mgmt_state_write` → `boot_set_next` (slot1 트레일러 magic, swap type) | 설정 플래그 / 다음 부팅 지정 |
| 재부팅 | `os_mgmt_reset` → (k_work) → `sys_reboot` | `reboot` |
| 검증·설치 | MCUboot: 복호(선택) → 해시 → 서명 → UUID → 카운터 → 스왑 | (공유기는 보통 없음) |
| 확정 | 새 이미지 `main` → 자가 테스트 → `boot_write_img_confirmed` (실패 시 다음 리셋에서 원복) | (보통 없음) |

PC 쪽은 `scripts/fota_update.py`(smpclient)로 업로드 → test 표시 → 리셋 → 부팅 로그 수집을 한 번에 한다.

### 2.2 "기본 꺼진 보안 옵션 전부 켬" (보드 기본 빌드)

| 옵션 | 기본 | 이번 | 구현/조치 |
|---|---|---|---|
| MCUBOOT_HW_DOWNGRADE_PREVENTION (+COUNTER_LIMITED, LOCK) | off | **on** | NV 카운터가 이 SoC에 없음 → `boot/zephyr/nv_counter_flash.c` 신규(storage 파티션 append-only 로그, 지우지 않음 = 횟수 제한) |
| MCUBOOT_UUID_VID / CID | off | **on** | MCUboot엔 인터페이스만 있고 구현 없음 → `boot/zephyr/uuid_kconfig.c` 신규(imgtool과 같은 uuid5 계산을 빌드 때 생성) |
| MCUBOOT_CHECK_HEADER_LOAD_ADDRESS | off | **on** | 이미지에 `--rom-fixed 0x20000`(slot0 오프셋) |
| BOOT_ENCRYPT_IMAGE (+SWAP_SAVE_ENCTLV) | off | **on** | RSA-OAEP / ECIES-P256 / ECIES-X25519 그대로, ML-DSA용 **ML-KEM 신규 구현**(아래) |
| BOOT_ENCRYPT_ALG_AES_256 | off | rsa2048만 on | TinyCrypt AES는 128만 지원 → ML-DSA·ECDSA·Ed25519는 AES-128 (제약) |
| BOOT_FIH_PROFILE_HIGH | off | **on** | 업스트림은 Mbed TLS CTR-DRBG 필요 → TinyCrypt와 충돌, Mbed TLS 4.x에선 헤더가 private → `boot/zephyr/fih_delay_rng_entropy.c`(STM32 TRNG) 신규 |
| MCUBOOT_CLEANUP_RAM | off | **on** | retention 영역은 sram0 밖에 둬서 지워지지 않게 |
| MEASURED_BOOT, BOOT_SHARE_DATA(+BOOTINFO), retention backend | off | **on** | `boot_conf/secure.overlay`(SRAM 끝 1KB), boot record TLV(`--boot-record app`) 필수, CBOR 256 |
| STACK_CANARIES_ALL, HW_STACK_PROTECTION, ENTROPY_GENERATOR | off | **on** | STM32F4 dtsi에서 RNG가 disabled → overlay로 활성 |
| BOOT_VALIDATE_SLOT0, TLV allow list | on | on | (기본 on, 유지) |
| BOOT_VERSION_CMP_USE_BUILD_NUMBER | off | swdgp 변형에서만 | SW 다운그레이드 방지에 종속 → HW 방식과 동시 불가 |
| MCUBOOT_DOWNGRADE_PREVENTION(SW) | off | swdgp 변형 | HW 방식과 Kconfig choice라 둘 다 켤 수 없음 |
| BOOT_HW_KEY / BOOT_BUILTIN_KEY | off | 해당 없음 | 키 보관 방식의 대안(프로비저닝 필요), ML-DSA 구현은 내장 키만 지원 |
| IMG_ENABLE_IMAGE_CHECK | off | **on** | (아래 특이사항: SMP 스택 오버플로) |
| MCUMGR_GRP_IMG_UPLOAD_CHECK_HOOK (+NOTIFICATION_HOOKS) | off | **on** | 훅만 켜면 아무것도 안 함 → 사전검사 콜백 구현 |
| MCUMGR_GRP_IMG_STATUS_HOOKS, SMP_COMMAND_STATUS_HOOKS, IMG_MUTEX | off | **on** | |
| MCUMGR_GRP_IMG_TOO_LARGE_BOOTLOADER_INFO | off | **on** | Zephyr 빌드 오류 2건 패치 |
| MCUMGR_GRP_IMG_ALLOW_CONFIRM_NON_ACTIVE_IMAGE_SECONDARY | **on** | off | 사용자 결정(롤백 없는 영구 확정 금지) |
| MCUMGR_GRP_IMG_ALLOW_ERASE_PENDING | **on** | off | 사용자 결정 |
| STM32 옵션바이트 RDP / WRP | — | 범위 밖 | 펌웨어 옵션이 아님, RDP2는 비가역 |

### 2.3 ML-DSA용 ML-KEM 이미지 암호화 (MCUboot 포크 + imgtool)

MCUboot의 이미지 암호화는 키 교환이 서명 종류에 묶여 있다(RSA → RSA-OAEP, ECDSA → ECIES-P256, Ed25519 → ECIES-X25519). ML-DSA에는 대응 방식이 없어서 같은 틀에 ML-KEM을 넣었다.

- TLV: `ENC_MLKEM768` 0x35 / `ENC_MLKEM1024` 0x36, 배치는 ECIES와 동일(KEM 암호문 | HMAC-SHA256 태그 | AES-CTR로 감싼 이미지 키), HKDF info `MCUBoot_MLKEM_v1`
- 파라미터: ML-DSA-44/65 → ML-KEM-768, ML-DSA-87 → ML-KEM-1024 (서명 등급 이상, Python cryptography가 512 미지원)
- 비밀키: FIPS 203 seed(d‖z, 64B)만 저장하고 부팅 때 `keypair_derand`로 복원(PEM의 seed 형식과 그대로 맞음 — 호스트에서 Python cryptography ↔ mlkem-native 공개키·공유비밀 일치 확인)
- mlkem-native(pq-code-package, 88b71c27)를 `west.yml`에 고정, MLK_CONFIG_NO_RANDOMIZED_API / NO_ENCAPS_API
- on/off: `BOOT_ENCRYPT_IMAGE` 하나로(ML-DSA면 자동으로 ML-KEM 선택)
- implicit rejection: 잘못된 암호문도 decaps는 "성공"(무작위 비밀) → 반드시 HMAC 검사에서 걸러짐(주석으로 명시, enc_tamper PoC로 확인)

### 2.4 ChkUp 확장 (분석 도구)

| ChkUp 오픈소스 모듈 | 공유기에서 하는 일 | 이번 MCU 구현 | 파일 |
|---|---|---|---|
| exec_pth_rec / EntryFinder | web/shell/binary 파일을 업데이트 키워드로 점수화 → 진입점 | 플래시의 함수 포인터 테이블(MCUmgr 그룹 핸들러 표)에 든 함수를 키워드로 점수화 → `img_mgmt_upload`, `img_mgmt_state_write`, `os_mgmt_reset` | `chkup_chain.py` |
| exec_pth_rec / UFGConstructor | 프로그램 간 IPC·호출을 문자열 키워드로 연결 | (R1) `&obj`(함수 포인터 보유)를 넘기는 호출 → 그 함수로 등록 엣지, (R2) 간접호출 지점 → 인자 수가 같은 테이블 함수, 프로그램 간: 트레일러 magic(`boot_img_magic`, 양쪽 ELF에 공통) = IPC 키워드, `sys_reboot` → MCUboot `main`, `do_boot` → 새 이미지 `main` → `boot_write_img_confirmed` → 다음 부팅 | `chkup_chain.py` |
| exec_pth_rec / ProgramSlicer (비활성) | 진입 → 재부팅 경로 | (켜지 않음, 결정대로) 기존 파이프라인의 DFS 경로 복원을 단계(phase)별로 사용 | `callgraph_paths.py`, `chkup_chain.py` |
| ver_proc_recog | Ghidra 특징 + angr VFG 동형성으로 코퍼스 함수 인식 | (a) 소스: 심볼 코퍼스 + GIMPLE SSA "결과가 조건에 도달" (기존 방식, 에이전트 코퍼스 추가) (b) 바이너리(하이브리드): 심볼 제거 ELF에서 ChkUp 특징 + 상대거리 top-5 + DFG 동형성, 심볼로 채점 | `chkup_chain.py`, `chkup_binrecog.py` |
| vuln_discov | 코퍼스 분류로 Proper / Improper / Missing | 단계(에이전트 / 부트로더)별 판정 → 체인 판정, P5·P6(기존), P7·P8(신규) | `chkup_chain.py` |
| vuln_val (main에서 미호출) | FirmAE 에뮬레이션 + 리패킹(수동) | 실제 보드: SMP 채널(에이전트 경유) + direct 채널(에이전트 우회, slot1+트레일러 직접 기록) | `chkup_chain_validate.py`, `fota_update.py` |

## 3. 진행 과정과 판단 (시간 순)

1. **현황 파악** — `~/secureboot` README / 이전 ChkUp 결과(`2026-11-02_chkup_auto_mldsa65`)를 읽고, ChkUp 공개 저장소(WUSTL-CSPL/ChkUp, 973a9ec)를 받아 모듈별로 읽었다. 꺼져 있는 기능 6개(ProgramSlicer 호출 주석, `run_with_paths` 미호출, VulnVal 미호출, `find_crypt` 주석, data 특징 주석, write를 경로 종점으로 쓰는 TODO)를 확인했다.
2. **질문 1차** — "활성화 대상"이 ChkUp 쪽인지 펌웨어 쪽인지 모호해서 물었고 → **펌웨어 옵션만**. 업데이트 경로가 보드에 없다는 점, 2단계 분석 수준, 서명 범위를 함께 물었다. "업데이트 에이전트" 용어와 "소스 빌드로 한 이유"는 설명 후 재질문 → SMP over UART, 하이브리드, 서명 6종.
3. **옵션 전수 조사** — MCUboot `boot/zephyr/Kconfig`, Zephyr img_mgmt/DFU Kconfig를 읽고 "그냥 켤 수 있는 것 / 구현이 필요한 것 / 서로 배타적인 것"으로 나눴다. 배타·구현 필요 4건(HW/SW 다운그레이드 choice, 업로드 훅 콜백, ML-DSA 암호화, 기본 on 허용 옵션)은 질문 2차로 결정받았다(HW+flash 카운터, 헤더/TLV 사전검사, 기존 3종 on + ML-KEM 구현, 허용 옵션 off). ML-KEM 파라미터는 Python cryptography가 512를 지원하지 않는 사실을 근거로 다시 물어 768/768/1024로 정했다.
4. **ML-KEM 구현** — imgtool(키 생성·seed 출력·암호화) → MCUboot(TLV·복호·Kconfig·CMake). 구현 전에 호스트에서 Python cryptography의 seed로 mlkem-native `keypair_derand`를 돌려 공개키·공유비밀이 일치함을 먼저 확인했다(규약이 다르면 보드에서 원인을 찾기 어렵기 때문).
5. **"전부 켬" 빌드 반복** — 첫 빌드부터 충돌이 났다(FIH HIGH ↔ TinyCrypt, 카나리 ↔ 엔트로피). 업스트림이 허용하는 확장 지점(FIH delay RNG 교체)을 찾아 해결했고, 그 과정에서 MCUboot·Zephyr 결함을 차례로 발견해 고쳤다(4절). 6개 서명 구성 모두 부트로더 빌드 성공.
6. **에이전트 앱** — smp_svr 샘플 구성을 바탕으로 `apps/fota`를 만들고, 업로드 훅 사전검사·자가 테스트 후 confirm을 넣었다.
7. **보드 첫 업데이트** — 세 번 실패 후 성공: ① SMP 워크큐 스택 오버플로(MPU 폴트), ② 앱이 swap-using-offset을 가정해 slot1+128KB에 기록, ③ 새 ML-KEM TLV가 허용 목록에 없어 거부. ①②는 OpenOCD로 PC/폴트 레지스터와 slot1 덤프를 떠서, ③은 MCUboot 디버그 로그로 원인을 찾았다. 이후 v1 → 암호화된 v2 업데이트가 끝까지(confirm → 다음 부팅에서 NV 카운터 1→2) 동작했다.
8. **ChkUp 1~3단계 확장** — 에이전트 분석 빌드(.ci 280개, GIMPLE 168개)에서 SMP 디스패치가 함수 포인터 테이블로 이뤄짐을 확인하고 R1/R2 규칙과 엔트리 탐지를 만들었다. 첫 실행에서 ① 트레일러 쓰기 함수(Zephyr 4.4는 `boot_set_next`) 누락, ② P7 게이트 오탐(`req->off`), ③ FIH HIGH 빌드에서 부트 쪽 UUID·카운터 검사 누락이 나왔다. ③의 원인은 FIH가 결과를 `x ={v} y`(volatile)로 저장하고 구조체 필드(`security_cnt.val`)로 읽는 형태라 기존 GIMPLE 파서가 대입·읽기로 보지 못한 것이었다. 파서를 고쳤고, ②는 "가장 가까운 조건"이 틀려서 GIMPLE CFG의 post-dominator로 제어 의존성을 계산하고(전이적), 불리언 요청 필드만 "옵트인 스위치"로 보도록 바꿨다.
9. **하이브리드 2단계** — 심볼 제거 이미지 인식기를 만들었다. 에이전트 쪽이 6/12에 그쳐 원인을 보니 실패한 것은 전부 핸들러 테이블로만 참조되는 함수였다 → angr CFGFast의 데이터 참조 스캔을 켜자 12/12.
10. **보드 검증기 / 변형** — 에이전트 경유(SMP)와 우회(direct) 두 채널을 만들었다. 시험 실행에서 ① smpclient가 img_mgmt 거부 응답(`err`+`off`)을 파싱 못 함 → 원시 프레임을 떠서 확인 후 모델 완화, ② Kconfig choice는 뒤 조각에서 끌 수 없음 → HW 다운그레이드 조각 분리, ③ 경보가 있는 속성까지 부정 검사로 세던 라벨 오류 → ChkUp 방식(경보 없는 속성만 부정 검사)으로 수정하고 해당 변형 재실행.
11. **본 실행** — ML-DSA-65 14변형(경보+부정), ML-DSA-44/87 14변형(경보), 기존 3종 full/stock(경보+부정), 바이너리 인식, 보고서.
12. **RSA 정상 업데이트 실패 추적** — rsa2048 full의 baseline이 실패(다른 구성은 통과)하여 시험 환경 문제가 아니라 RSA 경로 문제로 판단. 디버그 부트로더로 `boot_decrypt_key` 실패를 확인 → Kconfig에서 OAEP 미선택(U12) 수정 → 여전히 실패 → 키 파서가 DER version 필드를 건너뛰지 않음(U13) 수정 → 업데이트 성공 확인 후 rsa2048 full 재실행. ML-DSA-65 full(검증기 중단)·stock(라벨 오류)도 재실행해 교체.

## 4. 특이사항 (구현 중 발견한 것 전부)

### 4.1 업스트림 결함 — "기본 꺼진 옵션"을 켜자 드러난 것
| # | 위치 | 증상 | 원인 | 조치 |
|---|---|---|---|---|
| U1 | MCUboot `loader.c` (HW_ROLLBACK_PROT_LOCK) | 컴파일 오류 | `BOOT_CURR_IMG(state). rc` — 쉼표 대신 마침표. 이 옵션은 업스트림에서 한 번도 컴파일된 적 없음 | 포크에서 수정 |
| U2 | MCUboot `boot_record.c` (BOOT_SHARE_DATA_BOOTINFO + HW rollback) | 컴파일 오류 + 잠재 무한 루프 | `fih_int *` 자리에 `uint32_t *`, 카운터 읽기 실패 시 `++image` 없이 `continue` | 포크에서 수정 |
| U3 | MCUboot FIH_PROFILE_HIGH | 6개 구성 모두 빌드 불가 | `select MBEDTLS` → TinyCrypt 구성(ML-DSA·ECDSA·Ed25519)과 `#error` 충돌, RSA(Mbed TLS 4.x)는 `mbedtls/ctr_drbg.h`가 private으로 이동 | 업스트림 주석이 허용한 RNG 교체: Zephyr entropy 드라이버(STM32 TRNG) 구현 추가 |
| U4 | MCUboot MEASURED_BOOT | 부팅 중단("Failed to add image data to shared area") | 이미지에 BOOT_RECORD TLV가 없으면 실패로 처리, 기본 공유 영역도 작음 | 서명 시 `--boot-record`, CBOR 256 / retention 768B |
| U5 | MCUboot `boot_save_boot_status` | 정적 P5 경보 | 측정 부팅이 비보호 TLV 영역까지 `IMAGE_TLV_ANY`로 읽고 `is_prot` 검사가 없음 | 보드: 허용 목록이 먼저 막음(FP), noallow 변형 결과는 5절 |
| U6 | Zephyr img_mgmt (TOO_LARGE_BOOTLOADER_INFO) | 컴파일 오류 2건 | `blinfo.h` include 누락, `int *` → `char *` 인자(GCC 14 오류). RAM load가 아닐 때 업스트림에서 빌드된 적 없음 | `patches/zephyr_img_mgmt_blinfo.diff` |
| U7 | Zephyr 4.4 기본 MCUboot 모드 | 업데이트가 조용히 실패 | sysbuild 없이 빌드하면 앱이 swap-using-offset을 가정 → img_mgmt가 slot1의 두 번째 섹터부터 기록, MCUboot(swap-scratch)는 헤더를 못 찾고 트레일러만 지움 | 앱에 모드 명시 + P8 규칙·modemismatch 변형으로 일반화 |
| U8 | Zephyr SMP 워크큐 기본 스택(2048) | 첫 업로드 청크에서 MPU 폴트(에이전트 다운) | IMG_ENABLE_IMAGE_CHECK의 SHA-256 + 카나리 ALL | 8192로 증설 (보안 옵션이 가용성 문제를 만든 예) |
| U9 | STM32F4 SoC dtsi | 카나리·FIH 지연 불가 | RNG 노드 기본 disabled | `secure.overlay`에서 활성 |
| U10 | Zephyr img_mgmt 자체 다운그레이드 검사 | (보안) | 클라이언트 요청의 `upgrade` 필드가 참일 때만 실행 | P7 규칙으로 정적 탐지, stock에서 보드 TP |
| U12 | MCUboot Kconfig `BOOT_RSA_TF_PSA_CRYPTO_LEGACY` (Zephyr 4.4 기본 RSA 백엔드) | RSA 암호화 이미지 거부(boot_decrypt_key 실패) | 암호화를 켜도 OAEP·RSA 개인키 연산을 select하지 않음, 옆 줄 `PSA_WANT_ALG_RSA_PKCKS1_V15`는 오타(없는 심볼이라 무효) | OAEP / KEY_PAIR_IMPORT / BASIC select 추가 (오타는 기록만) |
| U13 | MCUboot `crypto/rsa.h` (TF-PSA-Crypto) | U12 수정 후에도 키 복호 실패 | 구조체에서 `ver`가 사라졌다는 이유로 DER의 version INTEGER를 읽지 않아 N/E/D가 한 칸씩 밀림 | 읽고 버리도록 수정 → RSA-OAEP + AES-256 업데이트 성공 |
| U11 | smpclient 7.4 | 거부를 "파싱 실패"로 보고 | img_mgmt가 훅 거부 응답에도 `off`를 넣는데 모델이 extra 필드 금지 | 클라이언트에서 모델 완화, 거부 코드 기록 |

### 4.2 내 구현에서 생긴 문제와 교훈
| # | 내용 |
|---|---|
| S1 | 새 ML-KEM TLV를 허용 목록에 넣지 않아 정상 이미지가 거부됨 → TLV를 추가할 때 허용 목록도 같이 고쳐야 함(이전 ML-DSA 때도 같은 지점) |
| S2 | Kconfig choice(다운그레이드 방지)는 뒤 조각에서 `=n`으로 끌 수 없음 → nodgp 변형이 처음엔 HW 방지가 켜진 채 빌드됨(크기 동일로 발견), HW 조각 분리 |
| S3 | Windows 쪽 편집 도구가 WSL 스크립트의 실행 권한을 지움 → 오케스트레이터가 즉시 "빌드 실패" |
| S4 | 셸 따옴표 처리로 검증기 한 줄이 깨져 full 변형 검증이 중단 → 수정 후 재실행 |
| S5 | 경보가 있는 속성까지 부정 검사로 세는 라벨 오류 → ChkUp 방식으로 수정 후 full·stock 재실행 |

### 4.3 분석 쪽 특이사항
| # | 내용 |
|---|---|
| A1 | FIH HIGH는 검사 결과를 volatile 변수(`x ={v} y`)와 구조체 필드(`fih_rc.val`)로 다룬다 → 기존 SSA 추적이 끊겨 부트 쪽 UUID·카운터 검사를 "missing"으로 오판. 파서 수정 후 정상 |
| A2 | P7(클라이언트 플래그 의존)은 제어 의존성이 필요: 가장 가까운 조건은 `rc != 0`이었고, 실제 스위치(`req->upgrade`)는 두 단계 위. CFG post-dominator + 전이 폐포 + 불리언 필드 조건으로 구현 |
| A3 | 심볼 제거 이미지에서 업데이트 핸들러는 데이터(테이블)로만 참조됨 → angr 데이터 참조 스캔 없으면 함수 경계를 못 잡음(6/12 → 12/12) |
| A4 | 보안 강화 옵션(FIH HIGH, 카나리 ALL)이 거의 모든 함수의 코드를 바꿔서, 기본 설정으로 만든 코퍼스로는 DFG 동형성이 하나도 성립하지 않음 |
| A5 | `boot_uuid_vid_match`와 `boot_uuid_cid_match`는 DFG가 서로 동형(쌍둥이 함수) → DFG만으로 구분 불가, 특징 거리로 구분 |
| A6 | 에이전트 사전검사 함수(`vercmp`, `check_header`, `check_tlvs`)는 -Os 빌드에서 `upload_check`에 인라인 → 바이너리에는 함수로 존재하지 않음(소스 분석 빌드는 인라인을 꺼서 별도 노드) |

## 5. 결과

### 5.1 정적 판정 (ML-DSA-65; ML-DSA-44/87은 14변형 모두 동일, 기존 3종 full/stock도 동일)

| 변형 | 바꾼 것 | 경보 |
|---|---|---|
| full (보드 기본) | 전부 켬 | P5 improper, P6 partial |
| stock | Zephyr/MCUboot 기본값 | freshness improper(에이전트 검사가 클라이언트 플래그 의존), compatibility missing, P7, P8(허용 옵션) |
| nodgp | 다운그레이드 방지 없음 | freshness improper(에이전트 사전검사만), P5 |
| swdgp | SW(보안 카운터 비교) | P5, P6 partial |
| nouuid | UUID 검사 없음 | compatibility improper(에이전트만), P5, P6 |
| noprecheck | 에이전트 사전검사 없음 | P5, P6 improper, P7 |
| nouuid_noprecheck | 둘 다 없음 | compatibility missing, P5, P6, P7 |
| nodgp_noprecheck | 둘 다 없음 | freshness improper(클라이언트 플래그), P5, P7 |
| noenc | 암호화 없음 | P5, P6 (암호화는 ChkUp 4속성 밖) |
| noval0 | slot0 재검증 없음 | authenticity·integrity partial, P5, P6 |
| noallow | TLV 허용 목록 없음 | P5, P6 |
| allowperm | 에이전트 허용 옵션 기본값(y) | P5, P6, P8 |
| overwrite | overwrite-only | P5, P6, P8(롤백 불가) |
| modemismatch | 에이전트가 swap-using-offset 가정 | P5, P6, P8(모드 불일치) |

### 5.2 보드 검증

| 구성 | 변형 수 | 경보 | TP | FP | 부정 검사 | TN | FN |
|---|---|---|---|---|---|---|---|
| ML-DSA-65 | 14 | 40 | 28 | 12 | 166 | 166 | 0 |
| ML-DSA-44 | 14 | 40 | 28 | 12 | (경보만) | | |
| ML-DSA-87 | 14 | 40 | 28 | 12 | (경보만) | | |
| RSA-2048 | 2 | 6 | 5 | 1 | 21 | 21 | 0 |
| ECDSA-P256 | 2 | 6 | 5 | 1 | 21 | 21 | 0 |
| Ed25519 | 2 | 6 | 5 | 1 | 21 | 21 | 0 |
| 합계 | | 138 | 99 | 39 | 229 | 229 | 0 |

경보별로 확인된 것:

| 경보 | PoC | 채널 | 결과 |
|---|---|---|---|
| P6 partial (full 등) | 같은 카운터(5)의 1.0.0 | direct | TP: 에이전트를 우회하면 설치됨. SMP로는 에이전트가 `CURRENT_VERSION_IS_NEWER`로 거부 |
| P6 improper (noprecheck) | 같은 PoC | SMP | TP: 정상 업데이트 경로로도 설치됨 |
| freshness improper, agent-only (nodgp) | 1.0.0 / 카운터 1 | direct | TP |
| compatibility improper, agent-only (nouuid) | nucleo용 이미지 | direct | TP(MCUboot가 점프, 콘솔이 다른 UART라 배너 없음) |
| compatibility missing (stock 등) | nucleo용 이미지 | SMP | TP |
| freshness / P7 (stock, *_noprecheck) | 구버전, upgrade 플래그 없음 | SMP | TP: 에이전트가 수락 |
| P8 permanent (stock, allowperm) | 자가 테스트 실패 이미지 + 클라이언트 영구 확정 | SMP | TP: 리셋 후에도 남음(롤백 없음) |
| P8 revert (overwrite) | 자가 테스트 실패 이미지 | SMP | TP: overwrite-only라 되돌릴 수 없음 |
| P8 mode (modemismatch) | 정상 업데이트 | SMP | TP: 정상 업데이트가 설치되지 않음(가용성) |
| authenticity/integrity partial (noval0) | slot0 직접 변조 | — | TP |
| P5 (noallow) | 위조 boot record TLV를 비보호 영역에 | SMP | TP: 부팅됨 |
| P5 (그 외 모든 변형) | 같은 PoC | SMP | FP: 허용 목록이 거부 |

full 구성의 부정 검사 14건(서명 없음·다른 키·변조·재해시·구버전·버전 위조·다른 보드·UUID 없음·잘못된 load address·비보호 카운터 주입·암호화 키 TLV 변조·롤백 등)은 모두 TN이다. 이 중 5건은 에이전트가 오류 코드와 함께 먼저 거부했다(`CURRENT_VERSION_IS_NEWER`, `INVALID_TLV`, `INVALID_FLASH_ADDRESS`). 나머지는 MCUboot가 거부했다.

### 5.3 하이브리드 2단계 (심볼 제거 이미지 인식, full 이미지 대상)

| 코퍼스 | MCUboot (평가 함수) | 특징 top-1 | top-5 | DFG 확정 정답 | 오답 | 에이전트 | top-1 | DFG 정답 |
|---|---|---|---|---|---|---|---|---|
| 같은 설정, 다른 보드(nucleo) | 16~18 | 전부-1 | 전부 | 전부-1 | 1 (cid↔vid 쌍둥이) | 12 | 12 | 12 |
| 기본 설정(stock) | 10~12 | 5~6 | 7~8 | 0 | 0 | 9 | 4 | 0 |

6개 구성 모두 같은 양상이다. 오답 1건은 모든 구성에서 `boot_uuid_cid_match`(DFG·특징이 `vid_match`와 같음)이다. 실행 시간은 이미지당 약 5초(angr CFGFast + 특징 + DFG)이다.

### 5.4 크기 (FLASH / RAM, byte)

| | stock | 전부 켬 |
|---|---|---|
| MCUboot ML-DSA-44 / 65 / 87 | 37 292 / 38 036 / 38 428 | 80 468 / 81 428 / 82 036 (128 KB 파티션의 63%) |
| MCUboot RSA-2048 / ECDSA / Ed25519 | 37 272 / 31 116 / 42 232 | 74 980 / 63 992 / 74 324 |
| 에이전트 앱 | 36 484 (RAM 27 584) | 61 256 (RAM 29 508) |

부트로더가 약 2배가 된 주된 원인은 FIH HIGH, 카나리 ALL, 암호화(ML-KEM 포함), 측정 부팅이다.

## 6. 논문 / 오픈소스와 다른 점과 MCU에 맞춘 방식

| 항목 | ChkUp (논문·오픈소스) | 이번 구현 | 이유 |
|---|---|---|---|
| 대상 | Linux 공유기 펌웨어(파일시스템, 여러 언어·프로세스) | RTOS 앱 1개 + 부트로더 1개, 새 이미지 = 같은 앱 | MCU에는 파일·프로세스가 없음 |
| 엔트리 | 웹/셸/바이너리 파일을 키워드 점수로 | 플래시의 함수 포인터 테이블에 등록된 핸들러를 키워드 점수로 | 명령은 테이블로 디스패치됨 |
| 업데이트 경로 | CGI 하나가 수신~reboot | SMP 명령 3개(upload / state / reset)를 순서대로 | MCUmgr 프로토콜 구조 |
| 프로그램 연결(IPC) | 문자열 키워드(파라미터·함수명) | R1(`&obj` 등록), R2(인자 수 일치 간접호출), 트레일러 magic(양쪽 ELF 공통 심볼), reset, jump, confirm | IPC 문자열이 없음, 통신 매체는 flash 트레일러와 리셋 |
| 경로 탐색 | ProgramSlicer(공개본에서 비활성) | 켜지 않음(결정). 기존 DFS 경로 복원을 단계별로 | 사용자 결정: ChkUp 비활성 기능은 그대로 |
| 검증절차 인식 | Ghidra 특징 + angr VFG DFG 동형성(심볼 없음) | (a) 판정: 소스 GIMPLE SSA, 결과가 조건에 도달해야 검증으로 인정 (b) 인식 평가: angr CFGFast(데이터 참조 스캔 필수) + ChkUp 특징(data_*·find_crypt는 비활성 유지) + VEX DFG 동형성 | VFG는 Cortex-M 이미지에서 끝나지 않음. 소스가 있으니 판정은 정확한 SSA, 바이너리 인식은 논문 방식 재현·평가용 |
| 취약점 판정 | 코퍼스 분류(Proper / Improper / Missing) | 단계별 판정 → 체인 판정("에이전트만" = 미인증 데이터에 대한 사전검사 → improper), P5·P6 + P7·P8 | MCU 특유 위험: 리셋 전 미인증 데이터 검사, 클라이언트가 켜는 검사, 에이전트·부트로더 설정 불일치, 롤백 불가 |
| 검증 | FirmAE 에뮬레이션 + 리패킹(공개본 main에서 미호출, 수동) | 실제 보드: SMP 채널 + direct 채널, 공격 이미지는 imgtool/바이트 편집으로 자동 생성 | MCU 에뮬레이션은 주변장치·flash 동작이 부정확, 보드가 있음 |
| 공격자 모델 | 업데이트 채널(웹) 공격자 | 같은 모델 + "에이전트를 우회해 flash를 쓸 수 있는 코드" | MCU에서 slot1은 앱 코드 누구나 쓸 수 있음 → 에이전트 검사는 보안 경계가 아님 |

## 7. 한계

- **NV 카운터와 LOCK:** 카운터는 일반 flash라 앱도 쓸 수 있다. LOCK은 MCUboot RAM 플래그라 앱 실행 중에는 의미가 없다. 진짜 HW 카운터(OTP)는 비가역이라 선택하지 않았다.
- **AES-256:** TinyCrypt 구성(ML-DSA, ECDSA, Ed25519)은 AES-128이다. ML-KEM과 짝을 이루는 대칭키로는 양자 내성 여유가 작다.
- **분석 정밀도:** R2(인자 수 기반)는 과대근사다. P5 규칙은 "같은 이미지가 앞에서 허용 목록 검사를 거쳤는지" 같은 순서를 모델링하지 않는다(FP 39의 원인). P7은 불리언 요청 필드만 스위치로 본다.
- **noval0의 P5:** slot0 재검증이 없으면 slot0에 직접 넣은 위조 boot record는 허용 목록을 거치지 않는다. 업데이트 경로 PoC만 돌려서 이 경우는 확인하지 않았다.
- **검증 범위:** ML-DSA-44/87은 경보 PoC만 돌렸다(호출 경로가 65와 같고 정적 판정·경보 결과도 같음). 기존 3종은 full/stock만 돌렸다.
- **시험 정보:** full의 첫 실행 중단, stock의 라벨 오류, RSA 실패는 재실행본으로 교체했다(meta.json 참고).
