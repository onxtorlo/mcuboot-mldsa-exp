/*
 * SPDX-License-Identifier: Apache-2.0
 *
 * FOTA application (update agent). The MCUmgr SMP handlers (img_mgmt upload /
 * state, os_mgmt reset) run from the system work queue; main() only prints
 * which image runs and confirms a test image after a self test.
 *
 * Console lines (parsed by scripts/chkup_validate.py):
 *   [<tag>] Hello World! <board>
 *   [<tag>] image <maj>.<min>.<rev>+<build> confirmed=<0|1>
 *   [<tag>] confirm: ok | confirm: failed <rc>
 */

#include <stdio.h>
#include <zephyr/kernel.h>
#include <zephyr/dfu/mcuboot.h>
#include <zephyr/storage/flash_map.h>
#include <zephyr/mgmt/mcumgr/grp/img_mgmt/img_mgmt.h>

#ifdef CONFIG_APP_UPLOAD_PRECHECK
int upload_check_init(void);
#endif

/* Minimal self test: the image runs, the flash map and the running image header are readable. */
static bool self_test(void)
{
	struct mcuboot_img_header hdr;

	if (IS_ENABLED(APP_SELFTEST_FAIL)) {
		return false;
	}

	return boot_read_bank_header(PARTITION_ID(slot0_partition), &hdr, sizeof(hdr)) == 0 &&
	       hdr.mcuboot_version == 1;
}

int main(void)
{
	struct image_version ver = {0};
	bool confirmed = boot_is_img_confirmed();

	printf("[%s] Hello World! %s\n", APP_TAG, CONFIG_BOARD_TARGET);
	(void)img_mgmt_my_version(&ver);
	printf("[%s] image %u.%u.%u+%u confirmed=%d\n", APP_TAG, ver.iv_major, ver.iv_minor,
	       ver.iv_revision, ver.iv_build_num, confirmed);

#ifdef CONFIG_APP_UPLOAD_PRECHECK
	upload_check_init();
#endif

	if (!confirmed) {
		int rc = -1;

		if (!IS_ENABLED(CONFIG_APP_CONFIRM_AFTER_SELF_TEST) || self_test()) {
			rc = boot_write_img_confirmed();
		}
		if (rc == 0) {
			printf("[%s] confirm: ok\n", APP_TAG);
		} else {
			printf("[%s] confirm: failed %d\n", APP_TAG, rc);
		}
	}

	return 0;
}
