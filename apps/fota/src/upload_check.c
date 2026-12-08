/*
 * SPDX-License-Identifier: Apache-2.0
 *
 * Update agent pre-check (CONFIG_APP_UPLOAD_PRECHECK), registered on the img_mgmt
 * upload check hook (MGMT_EVT_OP_IMG_MGMT_DFU_CHUNK): runs before each chunk is
 * written to slot1.
 *
 *   first chunk:  header magic; load address = primary slot (the image must be
 *                 built for slot0); version strictly greater than the running
 *                 image (always, not only when the client sets "upgrade");
 *                 header + body + protected TLVs fit the slot
 *   protected TLV area complete:
 *                 security counter >= the running image's; vendor and class
 *                 UUID equal to this device's
 *
 * None of this data is authenticated yet: MCUboot verifies the signature over
 * header + body + protected TLVs after the reset and remains the authority.
 * The pre-check only stops wrong images before they reach flash.
 *
 * A rejection is returned to the SMP client as an img group error:
 *   IMG_MGMT_ERR_INVALID_IMAGE_HEADER_MAGIC  bad header
 *   IMG_MGMT_ERR_INVALID_FLASH_ADDRESS       load address is not the primary slot
 *   IMG_MGMT_ERR_CURRENT_VERSION_IS_NEWER    version not greater / security counter lower
 *   IMG_MGMT_ERR_INVALID_IMAGE_TOO_LARGE     does not fit
 *   IMG_MGMT_ERR_INVALID_TLV                 UUID missing or wrong, TLV area malformed
 */

#include <string.h>
#include <zephyr/kernel.h>
#include <zephyr/storage/flash_map.h>
#include <zephyr/mgmt/mcumgr/mgmt/mgmt_defines.h>
#include <zephyr/mgmt/mcumgr/mgmt/callbacks.h>
#include <zephyr/mgmt/mcumgr/grp/img_mgmt/img_mgmt.h>
#include <zephyr/mgmt/mcumgr/grp/img_mgmt/img_mgmt_callbacks.h>

#include "app_uuid_values.h"

/* MCUboot image format (bootutil/image.h), kept local */
#define IMG_MAGIC          0x96f3b83du
#define TLV_PROT_MAGIC     0x6908u
#define TLV_SEC_CNT        0x50u
#define TLV_UUID_VID       0x74u
#define TLV_UUID_CID       0x75u
#define PROT_TLV_MAX       512u

struct img_hdr {
	uint32_t magic;
	uint32_t load_addr;
	uint16_t hdr_size;
	uint16_t protect_tlv_size;
	uint32_t img_size;
	uint32_t flags;
	struct image_version ver;
	uint32_t pad1;
} __packed;

struct tlv_info {
	uint16_t magic;
	uint16_t tlv_tot;
} __packed;

struct tlv_hdr {
	uint16_t type;
	uint16_t len;
} __packed;

#define SLOT0_ID   PARTITION_ID(slot0_partition)
#define SLOT0_OFF  PARTITION_OFFSET(slot0_partition)
#define SLOT1_SIZE PARTITION_SIZE(slot1_partition)

static const uint8_t expected_vid[16] = APP_UUID_VID_BYTES;
static const uint8_t expected_cid[16] = APP_UUID_CID_BYTES;

static struct {
	bool active;       /* a first chunk was accepted */
	bool tlv_checked;
	uint32_t prot_off;
	uint32_t prot_len;
	uint32_t prot_have;
	uint8_t prot[PROT_TLV_MAX];
} st;

static int vercmp(const struct image_version *a, const struct image_version *b)
{
	if (a->iv_major != b->iv_major) {
		return a->iv_major < b->iv_major ? -1 : 1;
	}
	if (a->iv_minor != b->iv_minor) {
		return a->iv_minor < b->iv_minor ? -1 : 1;
	}
	if (a->iv_revision != b->iv_revision) {
		return a->iv_revision < b->iv_revision ? -1 : 1;
	}
	if (a->iv_build_num != b->iv_build_num) {
		return a->iv_build_num < b->iv_build_num ? -1 : 1;
	}
	return 0;
}

/* Find a TLV in a protected TLV area held in memory. */
static const uint8_t *find_tlv(const uint8_t *area, uint32_t len, uint16_t type, uint16_t *out_len)
{
	const struct tlv_info *info = (const struct tlv_info *)area;
	uint32_t off = sizeof(*info);

	if (len < sizeof(*info) || info->magic != TLV_PROT_MAGIC || info->tlv_tot != len) {
		return NULL;
	}
	while (off + sizeof(struct tlv_hdr) <= len) {
		const struct tlv_hdr *t = (const struct tlv_hdr *)&area[off];

		off += sizeof(*t);
		if (off + t->len > len) {
			return NULL;
		}
		if (t->type == type) {
			*out_len = t->len;
			return &area[off];
		}
		off += t->len;
	}
	return NULL;
}

/* Security counter of the running image (protected TLV in slot0); 0 if none. */
static uint32_t running_security_counter(void)
{
	const struct flash_area *fa;
	struct img_hdr h;
	uint8_t area[PROT_TLV_MAX];
	const uint8_t *v;
	uint16_t vlen;
	uint32_t cnt = 0;

	if (flash_area_open(SLOT0_ID, &fa) != 0) {
		return 0;
	}
	if (flash_area_read(fa, 0, &h, sizeof(h)) == 0 && h.magic == IMG_MAGIC &&
	    h.protect_tlv_size != 0 && h.protect_tlv_size <= sizeof(area) &&
	    flash_area_read(fa, h.hdr_size + h.img_size, area, h.protect_tlv_size) == 0) {
		v = find_tlv(area, h.protect_tlv_size, TLV_SEC_CNT, &vlen);
		if (v != NULL && vlen == sizeof(cnt)) {
			memcpy(&cnt, v, sizeof(cnt));
		}
	}
	flash_area_close(fa);
	return cnt;
}

static int check_header(const struct img_mgmt_upload_req *req)
{
	struct img_hdr h;
	struct image_version cur;

	if (req->img_data.len < sizeof(h)) {
		return IMG_MGMT_ERR_INVALID_IMAGE_HEADER;
	}
	memcpy(&h, req->img_data.value, sizeof(h));
	if (h.magic != IMG_MAGIC) {
		return IMG_MGMT_ERR_INVALID_IMAGE_HEADER_MAGIC;
	}
	if (h.load_addr != SLOT0_OFF) {
		return IMG_MGMT_ERR_INVALID_FLASH_ADDRESS;
	}
	if (img_mgmt_my_version(&cur) != 0) {
		return IMG_MGMT_ERR_VERSION_GET_FAILED;
	}
	if (vercmp(&h.ver, &cur) <= 0) {
		return IMG_MGMT_ERR_CURRENT_VERSION_IS_NEWER;
	}
	if ((uint64_t)h.hdr_size + h.img_size + h.protect_tlv_size > SLOT1_SIZE ||
	    (req->size != SIZE_MAX && req->size > SLOT1_SIZE)) {
		return IMG_MGMT_ERR_INVALID_IMAGE_TOO_LARGE;
	}
	if (h.protect_tlv_size == 0 || h.protect_tlv_size > PROT_TLV_MAX) {
		/* No security counter / UUIDs, or an area too large to be ours */
		return IMG_MGMT_ERR_INVALID_TLV;
	}

	st.active = true;
	st.tlv_checked = false;
	st.prot_off = h.hdr_size + h.img_size;
	st.prot_len = h.protect_tlv_size;
	st.prot_have = 0;
	return 0;
}

static int check_tlvs(void)
{
	const uint8_t *v;
	uint16_t vlen;
	uint32_t cnt;

	v = find_tlv(st.prot, st.prot_len, TLV_SEC_CNT, &vlen);
	if (v == NULL || vlen != sizeof(cnt)) {
		return IMG_MGMT_ERR_INVALID_TLV;
	}
	memcpy(&cnt, v, sizeof(cnt));
	if (cnt < running_security_counter()) {
		return IMG_MGMT_ERR_CURRENT_VERSION_IS_NEWER;
	}
	v = find_tlv(st.prot, st.prot_len, TLV_UUID_VID, &vlen);
	if (v == NULL || vlen != sizeof(expected_vid) || memcmp(v, expected_vid, vlen) != 0) {
		return IMG_MGMT_ERR_INVALID_TLV;
	}
	v = find_tlv(st.prot, st.prot_len, TLV_UUID_CID, &vlen);
	if (v == NULL || vlen != sizeof(expected_cid) || memcmp(v, expected_cid, vlen) != 0) {
		return IMG_MGMT_ERR_INVALID_TLV;
	}
	return 0;
}

/* Copy the part of this chunk that falls into the protected TLV area. */
static void collect_tlvs(const struct img_mgmt_upload_req *req)
{
	uint32_t c_start = req->off;
	uint32_t c_end = req->off + req->img_data.len;
	uint32_t a_start = st.prot_off;
	uint32_t a_end = st.prot_off + st.prot_len;
	uint32_t from = MAX(c_start, a_start);
	uint32_t to = MIN(c_end, a_end);

	if (from < to) {
		memcpy(&st.prot[from - a_start], &req->img_data.value[from - c_start], to - from);
		st.prot_have += to - from;
	}
}

static enum mgmt_cb_return upload_check(uint32_t event, enum mgmt_cb_return prev_status,
					int32_t *rc, uint16_t *group, bool *abort_more, void *data,
					size_t data_size)
{
	const struct img_mgmt_upload_check *c = data;
	const struct img_mgmt_upload_req *req = c->req;
	int err = 0;

	ARG_UNUSED(event);
	ARG_UNUSED(abort_more);
	ARG_UNUSED(data_size);

	if (prev_status != MGMT_CB_OK) {
		return prev_status;
	}

	if (req->off == 0) {
		st.active = false;
		err = check_header(req);
	} else if (!st.active) {
		/* A continuation without an accepted first chunk */
		err = IMG_MGMT_ERR_INVALID_OFFSET;
	}

	if (err == 0 && !st.tlv_checked) {
		collect_tlvs(req);
		if (st.prot_have >= st.prot_len) {
			st.tlv_checked = true;
			err = check_tlvs();
		}
	}

	if (err != 0) {
		st.active = false;
		*rc = err;
		*group = MGMT_GROUP_ID_IMAGE;
		return MGMT_CB_ERROR_ERR;
	}
	return MGMT_CB_OK;
}

static struct mgmt_callback upload_cb = {
	.callback = upload_check,
	.event_id = MGMT_EVT_OP_IMG_MGMT_DFU_CHUNK,
};

int upload_check_init(void)
{
	mgmt_callback_register(&upload_cb);
	return 0;
}
