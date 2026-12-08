# Local patches to west modules

Measurement hooks (`MEASD` lines, see MCUboot `CONFIG_BOOT_MEASURE_SIG_DETAIL` /
`CONFIG_BOOT_MEASURE_SIG_PRIMS`) inside library modules that west fetches unmodified.
They compile to nothing unless the build is MCUboot with `CONFIG_BOOT_MEASURE_TIMING`.

| patch | module (west path) | base commit |
|---|---|---|
| tf-psa-crypto_boot_measure.diff | modules/crypto/tf-psa-crypto | dc575a2 |
| mldsa-native_boot_measure.diff | modules/crypto/mldsa-native | 3fc1998 |
| zephyr_img_mgmt_blinfo.diff | zephyr | v4.4.2 (dccb0959) |

`zephyr_img_mgmt_blinfo.diff` is a build fix, not a measurement hook: with
`CONFIG_MCUMGR_GRP_IMG_TOO_LARGE_BOOTLOADER_INFO` (FOTA app, `apps/fota/secure.conf`)
img_mgmt.c calls `blinfo_lookup()` without including `zephyr/retention/blinfo.h`
and passes an `int *` where it takes `char *` (an error with GCC 14). The code path is
only compiled with that option and without RAM load, so upstream never built it.

Apply after `west update` (from the workspace top, ~/secureboot):

    git -C modules/crypto/tf-psa-crypto apply ../../../mcuboot-mldsa-exp/patches/tf-psa-crypto_boot_measure.diff
    git -C modules/crypto/mldsa-native apply ../../../mcuboot-mldsa-exp/patches/mldsa-native_boot_measure.diff
    git -C zephyr apply ../mcuboot-mldsa-exp/patches/zephyr_img_mgmt_blinfo.diff

Undo: `git -C <module> checkout -- . && git -C <module> clean -f`
(`west update` keeps local changes; results record them in meta.json as
`tf_psa_crypto` / `mldsa_native` with `dirty` and `diff_sha1`).
