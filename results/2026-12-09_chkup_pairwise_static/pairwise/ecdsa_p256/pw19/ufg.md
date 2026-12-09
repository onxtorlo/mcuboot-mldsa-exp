# UFG (update flow graph) — agent + MCUboot

agent: /home/onxtorlo/secureboot/build/fota_v2_secure_pw19_callgraph
boot: /home/onxtorlo/secureboot/build/boot_ecdsa_p256_secure_all_chkup_pw19_callgraph

## Entry finder

| phase | entry | candidates (score) |
|---|---|---|
| upload | img_mgmt_upload | img_mgmt_upload(6), upload_check(5), img_mgmt_erase(1), img_mgmt_register_group(1), img_mgmt_state_read(1), img_mgmt_state_write(1) |
| mark | img_mgmt_state_write | img_mgmt_state_write(7), img_mgmt_state_read(2) |
| reset | os_mgmt_reset | os_mgmt_reset(5), os_mgmt_reset_work_handler(5) |

## Program edges

| from | to | kind | via |
|---|---|---|---|
| agent:upload | slot1 | flash write | flash_img_buffered_write, stream_flash_buffered_write |
| agent:mark | slot1 trailer | IPC (trailer magic, swap type) | boot_set_next, boot_write_image_ok, boot_write_magic, boot_write_swap_info |
| agent:reset | boot:main | reset | sys_reboot |
| boot:do_boot | agent:main | jump (new image) | do_boot |
| agent:confirm | boot (next reset) | IPC (image_ok) | boot_set_next, boot_write_image_ok, boot_write_img_confirmed, boot_write_magic, boot_write_swap_info |

UFG complete: True
new image confirms itself: True

## agent:upload (entry img_mgmt_upload, 75 functions)

```
img_mgmt_upload
  zcbor_map_decode_bulk
    memcmp [no definition]
  img_mgmt_take_lock
  img_mgmt_upload_inspect
    memcmp [no definition] (see above)
    img_mgmt_get_unused_slot_area_id
      img_mgmt_slot_in_use
        img_mgmt_slot_to_image
        img_mgmt_active_slot
        img_mgmt_get_next_boot_slot
          img_mgmt_active_slot (see above)
          mcuboot_swap_type_multi
            boot_swap_type_multi
              boot_read_swap_state_by_id
                flash_area_open [flash]
                boot_read_swap_state
                  boot_magic_off
                    flash_area_get_size
                  flash_area_read [flash]
                  bootutil_buffer_is_erased
                    flash_area_erased_val [flash]
                  boot_magic_decode
                    memcmp [no definition] (see above)
                  boot_swap_info_off
                    boot_copy_done_off
                      boot_image_ok_off
                        boot_magic_off (see above)
                  flash_area_read [flash] (see above)
                  bootutil_buffer_is_erased (see above)
                  boot_read_copy_done
                    boot_copy_done_off (see above)
                    boot_read_flag
                      flash_area_read [flash] (see above)
                      bootutil_buffer_is_erased (see above)
                      boot_flag_decode
                  boot_read_image_ok
                    boot_image_ok_off (see above)
                    boot_read_flag (see above)
                flash_area_close [flash]
              __flash_area_ids_for_slot
              boot_read_swap_state_by_id (see above)
              __flash_area_ids_for_slot (see above)
              boot_magic_compatible_check
              boot_magic_compatible_check (see above)
          img_mgmt_get_opposite_slot
      img_mgmt_flash_area_id
    flash_area_open [flash] (see above)
    flash_area_close [flash] (see above)
    blinfo_lookup
      retention_read
        retention_lock_take
        retention_lock_release
      retention_read (see above)
      retention_read (see above)
      retention_init  <R1:retention_read(&__device_dts_ord_241)>
    flash_area_close [flash] (see above)
    flash_area_close [flash] (see above)
    img_mgmt_my_version
      img_mgmt_read_info
        img_mgmt_erased_val
          img_mgmt_flash_area_id (see above)
          flash_area_open [flash] (see above)
          flash_area_erased_val [flash] (see above)
          flash_area_close [flash] (see above)
        boot_get_image_start_offset
          flash_area_open [flash] (see above)
          mcuboot_swap_type_multi (see above)
          flash_area_get_sectors [flash]
          flash_area_close [flash] (see above)
        img_mgmt_read
          img_mgmt_flash_area_id (see above)
          flash_area_open [flash] (see above)
          flash_area_read [flash] (see above)
          flash_area_close [flash] (see above)
        img_mgmt_flash_area_id (see above)
        memset [no definition]
        boot_get_image_start_offset (see above)
        img_mgmt_flash_area_id (see above)
        img_mgmt_find_tlvs
          img_mgmt_read (see above)
        img_mgmt_find_tlvs (see above)
        img_mgmt_read (see above)
        img_mgmt_read (see above)
    img_mgmt_vercmp
    img_mgmt_flash_check_empty
      flash_area_open [flash] (see above)
      img_mgmt_flash_check_empty_inner
        flash_area_erased_val [flash] (see above)
        flash_area_read [flash] (see above)
      flash_area_close [flash] (see above)
  mgmt_callback_notify
    upload_check  <R2:7args>
      check_header
        img_mgmt_my_version (see above)
        vercmp
      collect_tlvs
      check_tlvs
        find_tlv
        running_security_counter
          flash_area_open [flash] (see above)
          flash_area_read [flash] (see above)
          flash_area_read [flash] (see above)
          find_tlv (see above)
          flash_area_close [flash] (see above)
        find_tlv (see above)
        memcmp [no definition] (see above)
        find_tlv (see above)
        memcmp [no definition] (see above)
  smp_add_cmd_err
  img_mgmt_upload_good_rsp
  img_mgmt_release_lock
  mgmt_callback_notify (see above)
  smp_add_cmd_err (see above)
  mgmt_callback_notify (see above)
  flash_img_check
    flash_area_open [flash] (see above)
    boot_get_image_start_offset (see above)
    flash_area_check_int_sha256 [flash]
    flash_area_close [flash] (see above)
  img_mgmt_erase_image_data
    flash_area_open [flash] (see above)
    flash_area_get_device [flash]
    boot_get_image_start_offset (see above)
    flash_area_flatten [flash]
    boot_get_trailer_status_offset
    flash_area_flatten [flash] (see above)
    flash_area_close [flash] (see above)
  smp_add_cmd_err (see above)
  img_mgmt_write_image_data
    flash_img_init_id
      flash_area_open [flash] (see above)
      flash_area_get_device [flash] (see above)
      flash_area_sectors [flash]
      flash_area_close [flash] (see above)
      flash_area_close [flash] (see above)
      flash_check_erased
        flash_area_erased_val [flash] (see above)
        flash_area_read [flash] (see above)
      flash_area_flatten [flash] (see above)
      flash_area_close [flash] (see above)
      stream_flash_init [flash]
    flash_img_buffered_write [write]
      stream_flash_buffered_write [flash] [write]
      flash_area_close [flash] (see above)
  smp_add_cmd_err (see above)
  flash_img_init_id (see above)
  flash_img_check (see above)
  mgmt_callback_notify (see above)
  mgmt_callback_notify (see above)
  img_mgmt_upload_log
    img_mgmt_read_info (see above)
  mgmt_callback_notify (see above)
  mgmt_callback_notify (see above)
  img_mgmt_reset_upload
    img_mgmt_take_lock (see above)
    img_mgmt_release_lock (see above)
  img_mgmt_upload_good_rsp (see above)
  img_mgmt_reset_upload (see above)
  img_mgmt_release_lock (see above)
```

## agent:mark (entry img_mgmt_state_write, 64 functions)

```
img_mgmt_state_write
  zcbor_map_decode_bulk
    memcmp [no definition]
  img_mgmt_take_lock
  img_mgmt_active_image
  img_mgmt_active_slot
  smp_add_cmd_err
  smp_add_cmd_err (see above)
  img_mgmt_find_by_hash
    img_mgmt_read_info
      img_mgmt_erased_val
        img_mgmt_flash_area_id
        flash_area_open [flash]
        flash_area_erased_val [flash]
        flash_area_close [flash]
      boot_get_image_start_offset
        flash_area_open [flash] (see above)
        mcuboot_swap_type_multi
          boot_swap_type_multi
            boot_read_swap_state_by_id
              flash_area_open [flash] (see above)
              boot_read_swap_state
                boot_magic_off
                  flash_area_get_size
                flash_area_read [flash]
                bootutil_buffer_is_erased
                  flash_area_erased_val [flash] (see above)
                boot_magic_decode
                  memcmp [no definition] (see above)
                boot_swap_info_off
                  boot_copy_done_off
                    boot_image_ok_off
                      boot_magic_off (see above)
                flash_area_read [flash] (see above)
                bootutil_buffer_is_erased (see above)
                boot_read_copy_done
                  boot_copy_done_off (see above)
                  boot_read_flag
                    flash_area_read [flash] (see above)
                    bootutil_buffer_is_erased (see above)
                    boot_flag_decode
                boot_read_image_ok
                  boot_image_ok_off (see above)
                  boot_read_flag (see above)
              flash_area_close [flash] (see above)
            __flash_area_ids_for_slot
            boot_read_swap_state_by_id (see above)
            __flash_area_ids_for_slot (see above)
            boot_magic_compatible_check
            boot_magic_compatible_check (see above)
        flash_area_get_sectors [flash]
        flash_area_close [flash] (see above)
      img_mgmt_read
        img_mgmt_flash_area_id (see above)
        flash_area_open [flash] (see above)
        flash_area_read [flash] (see above)
        flash_area_close [flash] (see above)
      img_mgmt_flash_area_id (see above)
      memset [no definition]
      boot_get_image_start_offset (see above)
      img_mgmt_flash_area_id (see above)
      img_mgmt_find_tlvs
        img_mgmt_read (see above)
      img_mgmt_find_tlvs (see above)
      img_mgmt_read (see above)
      img_mgmt_read (see above)
    memcmp [no definition] (see above)
  smp_add_cmd_err (see above)
  img_mgmt_set_next_boot_slot
    img_mgmt_slot_to_image
    img_mgmt_active_slot (see above)
    img_mgmt_get_next_boot_slot
      img_mgmt_active_slot (see above)
      mcuboot_swap_type_multi (see above)
      img_mgmt_get_opposite_slot
    img_mgmt_active_image (see above)
    img_mgmt_set_next_boot_slot_common
      img_mgmt_flash_area_id (see above)
      flash_area_open [flash] (see above)
      boot_set_next [trailer]
        boot_read_swap_state (see above)
        boot_write_image_ok [trailer]
          boot_image_ok_off (see above)
          boot_write_trailer_flag
            boot_write_trailer
              flash_area_align [flash]
              flash_area_erased_val [flash] (see above)
              memset [no definition] (see above)
              flash_area_write [flash] [write]
        boot_write_magic [trailer]
          boot_magic_off (see above)
          flash_area_erased_val [flash] (see above)
          flash_area_write [flash] [write] (see above)
        boot_write_image_ok [trailer] (see above)
        boot_write_swap_info [trailer]
          boot_swap_info_off (see above)
          boot_write_trailer (see above)
      flash_area_close [flash] (see above)
      img_mgmt_slot_to_image (see above)
      mgmt_callback_notify
        upload_check  <R2:7args>
          check_header
            img_mgmt_my_version
              img_mgmt_read_info (see above)
            vercmp
          collect_tlvs
          check_tlvs
            find_tlv
            running_security_counter
              flash_area_open [flash] (see above)
              flash_area_read [flash] (see above)
              flash_area_read [flash] (see above)
              find_tlv (see above)
              flash_area_close [flash] (see above)
            find_tlv (see above)
            memcmp [no definition] (see above)
            find_tlv (see above)
            memcmp [no definition] (see above)
  smp_add_cmd_err (see above)
  img_mgmt_state_read
    img_mgmt_take_lock (see above)
    img_mgmt_get_next_boot_slot (see above)
    img_mgmt_active_slot (see above)
    img_mgmt_get_opposite_slot (see above)
    img_mgmt_state_encode_slot
      img_mgmt_read_info (see above)
      img_mgmt_ver_str
        snprintf [no definition]
        snprintf [no definition] (see above)
    img_mgmt_state_encode_slot (see above)
    img_mgmt_state_encode_slot (see above)
    img_mgmt_state_encode_slot (see above)
    img_mgmt_release_lock
  img_mgmt_release_lock (see above)
  img_mgmt_release_lock (see above)
```

## agent:reset (entry os_mgmt_reset, 3 functions)

```
os_mgmt_reset
  os_mgmt_reset_work_handler  <R1:k_work_schedule(&os_mgmt_reset_work)>
    sys_reboot [reboot]
```

## boot (entry main, 182 functions)

```
main
  fih_delay_random_uchar
    fih_panic_loop
  fih_panic_loop (see above)
  mcuboot_watchdog_setup
  mcuboot_watchdog_feed
  os_heap_init
  fih_cfi_get_and_increment
    fih_panic_loop (see above)
  boot_uuid_init
    fih_cfi_decrement
      fih_panic_loop (see above)
  fih_cfi_validate
    fih_panic_loop (see above)
  fih_panic_loop (see above)
  fih_cfi_get_and_increment (see above)
  boot_go
    fih_delay_random_uchar (see above)
    fih_panic_loop (see above)
    boot_state_init
      boot_enc_init
    fih_cfi_get_and_increment (see above)
    context_boot_go
      fih_delay_random_uchar (see above)
      fih_panic_loop (see above)
      boot_open_all_flash_areas
        flash_area_id_from_multi_image_slot
          __flash_area_ids_for_slot
          __flash_area_ids_for_slot (see above)
        flash_area_open [flash]
      fih_panic_loop (see above)
      boot_read_sectors
        boot_initialize_area
          __flash_area_ids_for_slot (see above)
          __flash_area_ids_for_slot (see above)
          flash_area_get_sectors [flash]
        __flash_area_ids_for_slot (see above)
        boot_initialize_area (see above)
        __flash_area_ids_for_slot (see above)
        boot_write_sz
          flash_area_align [flash]
      boot_prepare_image_for_update
        fih_delay_random_uchar (see above)
        fih_panic_loop (see above)
        boot_read_image_headers
          boot_img_hdr
          boot_read_image_header
            boot_swap_type_multi
              boot_read_swap_state_by_id
                flash_area_open [flash] (see above)
                boot_read_swap_state
                  boot_magic_off
                    flash_area_get_size
                  flash_area_read [flash]
                  bootutil_buffer_is_erased
                    flash_area_erased_val
                  boot_magic_decode
                    memcmp [no definition]
                  boot_swap_info_off
                    boot_copy_done_off
                      boot_image_ok_off
                        boot_magic_off (see above)
                  flash_area_read [flash] (see above)
                  bootutil_buffer_is_erased (see above)
                  boot_read_copy_done
                    boot_copy_done_off (see above)
                    boot_read_flag
                      flash_area_read [flash] (see above)
                      bootutil_buffer_is_erased (see above)
                      boot_flag_decode
                  boot_read_image_ok
                    boot_image_ok_off (see above)
                    boot_read_flag (see above)
                flash_area_close [flash]
              __flash_area_ids_for_slot (see above)
              boot_read_swap_state_by_id (see above)
              __flash_area_ids_for_slot (see above)
              boot_magic_compatible_check
              boot_magic_compatible_check (see above)
            boot_img_sector_size
              flash_sector_get_size
            boot_status_is_reset
            boot_find_status
              flash_area_read [flash] (see above)
              boot_magic_off (see above)
              flash_area_get_id
              boot_magic_decode (see above)
            boot_read_swap_size
              boot_swap_size_off
                boot_unprotected_tlv_sizes_off
                  boot_swap_info_off (see above)
              flash_area_read [flash] (see above)
            find_last_idx
              boot_img_sector_size (see above)
            boot_img_sector_size (see above)
            boot_swap_type_multi (see above)
            boot_swap_type_multi (see above)
            boot_img_sector_size (see above)
            flash_area_read [flash] (see above)
            boot_swap_type_multi (see above)
            boot_img_sector_size (see above)
            flash_area_read [flash] (see above)
        app_max_size
          boot_trailer_sz
            boot_status_sz
              boot_status_entry_sz
          boot_img_sector_size (see above)
          boot_img_num_sectors
          boot_img_num_sectors (see above)
        boot_slots_compatible
          boot_img_num_sectors (see above)
          boot_img_num_sectors (see above)
          boot_img_sector_size (see above)
          boot_img_sector_size (see above)
          swap_write_block_size_check
          boot_img_sector_size (see above)
        boot_status_reset
          memset [no definition]
        swap_read_status
          swap_status_source
            boot_read_swap_state (see above)
            boot_read_swap_state (see above)
          swap_read_status_bytes
            boot_status_entries
              flash_area_get_id (see above)
              __flash_area_ids_for_slot (see above)
              __flash_area_ids_for_slot (see above)
            boot_status_off
              flash_area_align [flash] (see above)
              boot_trailer_sz (see above)
              flash_area_get_size (see above)
            flash_area_read [flash] (see above)
            bootutil_buffer_is_erased (see above)
          boot_swap_info_off (see above)
          flash_area_read [flash] (see above)
          bootutil_buffer_is_erased (see above)
        boot_read_image_headers (see above)
        boot_status_is_reset (see above)
        boot_status_is_reset (see above)
        boot_complete_partial_swap
          boot_swap_image
            boot_status_is_reset (see above)
            boot_img_hdr (see above)
            boot_read_image_size
              boot_img_hdr (see above)
              flash_area_read [flash] (see above)
              flash_area_read [flash] (see above)
              flash_area_close [flash] (see above)
            boot_enc_load
              boot_enc_valid
              boot_get_state_secondary_offset
              bootutil_tlv_iter_begin
                flash_area_read [flash] (see above)
                flash_area_read [flash] (see above)
              bootutil_tlv_iter_next
                flash_area_read [flash] (see above)
              flash_area_read [flash] (see above)
              boot_decrypt_key
                boot_enc_retrieve_private_key
                parse_priv_enckey
                  mbedtls_asn1_get_tag [crypto]
                  mbedtls_asn1_get_int [crypto]
                  mbedtls_asn1_get_alg [crypto]
                  memcmp [no definition] (see above)
                  memcmp [no definition] (see above)
                  mbedtls_asn1_get_tag [crypto] (see above)
                  mbedtls_asn1_get_tag [crypto] (see above)
                  mbedtls_asn1_get_int [crypto] (see above)
                  mbedtls_asn1_get_tag [crypto] (see above)
                bootutil_ecdh_p256_shared_secret
                  uECC_secp256r1 [crypto]
                  uECC_valid_public_key [crypto]
                  uECC_secp256r1 [crypto] (see above)
                  uECC_shared_secret [crypto]
                hkdf
                  bootutil_hmac_sha256_set_key
                    tc_hmac_set_key [crypto]
                    tc_hmac_init [crypto]
                  bootutil_hmac_sha256_update
                    tc_hmac_update [crypto]
                  bootutil_hmac_sha256_finish
                    tc_hmac_final [crypto]
                  bootutil_hmac_sha256_set_key (see above)
                  bootutil_hmac_sha256_update (see above)
                  bootutil_hmac_sha256_update (see above)
                  bootutil_hmac_sha256_update (see above)
                  bootutil_hmac_sha256_finish (see above)
                bootutil_hmac_sha256_set_key (see above)
                bootutil_hmac_sha256_update (see above)
                bootutil_hmac_sha256_finish (see above)
                bootutil_constant_time_compare
                bootutil_aes_ctr_set_key
                  tc_aes128_set_encrypt_key [crypto]
                bootutil_aes_ctr_decrypt [no definition]
            boot_enc_set_key
              bootutil_aes_ctr_set_key (see above)
              boot_enc_drop
            memset [no definition] (see above)
            boot_img_hdr (see above)
            boot_read_image_size (see above)
            boot_enc_load (see above)
            boot_enc_set_key (see above)
            memset [no definition] (see above)
            boot_find_status (see above)
            boot_read_swap_size (see above)
            boot_enc_init (see above)
            boot_read_enc_key
              boot_enc_key_off
                boot_swap_size_off (see above)
              flash_area_read [flash] (see above)
            boot_enc_set_key (see above)
            flash_area_close [flash] (see above)
            swap_run
              find_last_idx (see above)
              boot_img_sector_size (see above)
              boot_status_is_reset (see above)
              boot_trailer_sz (see above)
              boot_img_num_sectors (see above)
              fixup_revert
                boot_read_swap_state (see above)
                swap_scramble_trailer_sectors
                  boot_trailer_scramble_offset
                    flash_area_align [flash] (see above)
                    flash_area_align [flash] (see above)
                    flash_area_get_sector
                    flash_area_get_size (see above)
                    boot_trailer_sz (see above)
                    flash_sector_get_off
                  boot_scramble_region
                    boot_erase_region
                      flash_area_get_size (see above)
                      flash_area_get_sector (see above)
                      flash_sector_get_off (see above)
                      flash_area_get_sector (see above)
                      flash_sector_get_off (see above)
                      flash_area_get_sector (see above)
                      flash_sector_get_off (see above)
                      flash_sector_get_size (see above)
                      flash_area_erase [flash]
                      mcuboot_watchdog_feed (see above)
                  flash_area_get_size (see above)
                boot_write_copy_done
                  boot_copy_done_off (see above)
                  boot_write_trailer_flag
                    boot_write_trailer
                      flash_area_align [flash] (see above)
                      flash_area_erased_val (see above)
                      memset [no definition] (see above)
                      flash_area_write [flash] [write]
                swap_status_init
                  boot_read_swap_state (see above)
                  boot_write_swap_info [trailer]
                    boot_swap_info_off (see above)
                    boot_write_trailer (see above)
                  boot_write_image_ok [trailer]
                    boot_image_ok_off (see above)
                    boot_write_trailer_flag (see above)
                  boot_write_swap_size
                    boot_swap_size_off (see above)
                    boot_write_trailer (see above)
                  boot_write_unprotected_tlv_sizes
                    boot_unprotected_tlv_sizes_off (see above)
                    boot_write_trailer (see above)
                  boot_write_enc_keys
                    boot_enc_key_off (see above)
                    flash_area_write [flash] [write] (see above)
                  boot_write_magic [trailer]
                    boot_magic_off (see above)
                    flash_area_erased_val (see above)
                    flash_area_write [flash] [write] (see above)
              swap_scramble_trailer_sectors (see above)
              swap_status_init (see above)
              swap_scramble_trailer_sectors (see above)
              boot_read_unprotected_tlv_sizes
                boot_unprotected_tlv_sizes_off (see above)
                flash_area_read [flash] (see above)
              boot_swap_type_multi (see above)
              boot_swap_sectors_revert
                boot_img_sector_off
                  flash_sector_get_off (see above)
                  flash_sector_get_off (see above)
                boot_img_sector_off (see above)
                boot_erase_region (see above)
                boot_copy_region
                  flash_area_get_id (see above)
                  flash_area_get_id (see above)
                  boot_img_hdr (see above)
                  boot_img_hdr (see above)
                  flash_area_read [flash] (see above)
                  boot_enc_encrypt
                    bootutil_aes_ctr_encrypt
                      common_bootutil_aes_ctr_crypt
                        tc_ctr_mode [crypto]
                  boot_enc_decrypt
                  flash_area_write [flash] [write] (see above)
                  mcuboot_watchdog_feed (see above)
                boot_write_status
                  boot_status_off (see above)
                  boot_status_internal_off
                  flash_area_align [flash] (see above)
                  flash_area_erased_val (see above)
                  memset [no definition] (see above)
                  flash_area_write [flash] [write] (see above)
                boot_erase_region (see above)
                boot_copy_region (see above)
                boot_write_status (see above)
              boot_img_sector_off (see above)
              boot_scramble_region (see above)
              swap_scramble_trailer_sectors (see above)
              boot_swap_sectors
                boot_img_sector_off (see above)
                boot_img_sector_off (see above)
                boot_img_sector_off (see above)
                boot_erase_region (see above)
                boot_copy_region (see above)
                boot_write_status (see above)
                boot_erase_region (see above)
                boot_copy_region (see above)
                boot_write_status (see above)
          swap_set_image_ok
            flash_area_open [flash] (see above)
            __flash_area_ids_for_slot (see above)
            boot_read_swap_state (see above)
            boot_write_image_ok [trailer] (see above)
            flash_area_close [flash] (see above)
          swap_set_copy_done
            flash_area_open [flash] (see above)
            __flash_area_ids_for_slot (see above)
            boot_write_copy_done (see above)
            flash_area_close [flash] (see above)
        boot_read_image_headers (see above)
        boot_validated_swap_type
          fih_delay_random_uchar (see above)
          fih_panic_loop (see above)
          boot_swap_type_multi (see above)
          fih_cfi_get_and_increment (see above)
          boot_validate_slot
            fih_delay_random_uchar (see above)
            fih_panic_loop (see above)
            boot_img_hdr (see above)
            boot_check_header_erased
              boot_img_hdr (see above)
              bootutil_buffer_is_erased (see above)
            swap_scramble_trailer_sectors (see above)
            boot_status_is_reset (see above)
            flash_area_read [flash] (see above)
            fih_cfi_decrement (see above)
            boot_check_header_valid
              boot_img_hdr (see above)
              boot_u32_safe_add
              boot_u32_safe_add (see above)
              flash_area_get_size (see above)
            fih_cfi_get_and_increment (see above)
            boot_check_image
              fih_delay_random_uchar (see above)
              fih_panic_loop (see above)
              boot_img_hdr (see above)
              flash_area_get_id (see above)
              boot_enc_load (see above)
              fih_cfi_decrement (see above)
              boot_enc_set_key (see above)
              fih_cfi_decrement (see above)
              fih_cfi_get_and_increment (see above)
              bootutil_img_validate
                fih_delay_random_uchar (see above)
                fih_panic_loop (see above)
                bootutil_img_hash
                  flash_area_get_id (see above)
                  boot_enc_valid (see above)
                  boot_get_state_secondary_offset (see above)
                  bootutil_sha_init
                    tc_sha256_init [crypto]
                  bootutil_sha_update
                    tc_sha256_update [crypto]
                  flash_area_read [flash] (see above)
                  flash_area_get_id (see above)
                  flash_area_id_to_multi_image_slot
                    __flash_area_ids_for_slot (see above)
                    __flash_area_ids_for_slot (see above)
                  boot_enc_decrypt (see above)
                  bootutil_sha_update (see above)
                  bootutil_sha_finish
                    tc_sha256_final [crypto]
                boot_get_state_secondary_offset (see above)
                bootutil_tlv_iter_begin (see above)
                bootutil_max_image_size
                  app_max_size (see above)
                bootutil_tlv_iter_next (see above)
                flash_area_read [flash] (see above)
                fih_cfi_get_and_increment (see above)
                boot_fih_memequal
                  fih_delay_random_uchar (see above)
                  fih_panic_loop (see above)
                  fih_cfi_decrement (see above)
                fih_cfi_validate (see above)
                flash_area_read [flash] (see above)
                bootutil_find_key
                  bootutil_sha_init (see above)
                  bootutil_sha_update (see above)
                  bootutil_sha_finish (see above)
```

## agent:confirm (entry main, 55 functions)

```
main
  boot_is_img_confirmed
    flash_area_open [flash]
    boot_read_swap_state
      boot_magic_off
        flash_area_get_size
      flash_area_read [flash]
      bootutil_buffer_is_erased
        flash_area_erased_val [flash]
      boot_magic_decode
        memcmp [no definition]
      boot_swap_info_off
        boot_copy_done_off
          boot_image_ok_off
            boot_magic_off (see above)
      flash_area_read [flash] (see above)
      bootutil_buffer_is_erased (see above)
      boot_read_copy_done
        boot_copy_done_off (see above)
        boot_read_flag
          flash_area_read [flash] (see above)
          bootutil_buffer_is_erased (see above)
          boot_flag_decode
      boot_read_image_ok
        boot_image_ok_off (see above)
        boot_read_flag (see above)
  printf [no definition]
  img_mgmt_my_version
    img_mgmt_read_info
      img_mgmt_erased_val
        img_mgmt_flash_area_id
        flash_area_open [flash] (see above)
        flash_area_erased_val [flash] (see above)
        flash_area_close [flash]
      boot_get_image_start_offset
        flash_area_open [flash] (see above)
        mcuboot_swap_type_multi
          boot_swap_type_multi
            boot_read_swap_state_by_id
              flash_area_open [flash] (see above)
              boot_read_swap_state (see above)
              flash_area_close [flash] (see above)
            __flash_area_ids_for_slot
            boot_read_swap_state_by_id (see above)
            __flash_area_ids_for_slot (see above)
            boot_magic_compatible_check
            boot_magic_compatible_check (see above)
        flash_area_get_sectors [flash]
        flash_area_close [flash] (see above)
      img_mgmt_read
        img_mgmt_flash_area_id (see above)
        flash_area_open [flash] (see above)
        flash_area_read [flash] (see above)
        flash_area_close [flash] (see above)
      img_mgmt_flash_area_id (see above)
      memset [no definition]
      boot_get_image_start_offset (see above)
      img_mgmt_flash_area_id (see above)
      img_mgmt_find_tlvs
        img_mgmt_read (see above)
      img_mgmt_find_tlvs (see above)
      img_mgmt_read (see above)
      img_mgmt_read (see above)
  printf [no definition] (see above)
  upload_check_init
    mgmt_callback_register
    upload_check  <R1:mgmt_callback_register(&upload_cb)>
      check_header
        img_mgmt_my_version (see above)
        vercmp
      collect_tlvs
      check_tlvs
        find_tlv
        running_security_counter
          flash_area_open [flash] (see above)
          flash_area_read [flash] (see above)
          flash_area_read [flash] (see above)
          find_tlv (see above)
          flash_area_close [flash] (see above)
        find_tlv (see above)
        memcmp [no definition] (see above)
        find_tlv (see above)
        memcmp [no definition] (see above)
  self_test
    boot_read_bank_header
      boot_read_v1_header
        boot_get_image_start_offset (see above)
        flash_area_open [flash] (see above)
        flash_area_read [flash] (see above)
        flash_area_close [flash] (see above)
  boot_write_img_confirmed [trailer]
    flash_area_open [flash] (see above)
    boot_set_next [trailer]
      boot_read_swap_state (see above)
      boot_write_image_ok [trailer]
        boot_image_ok_off (see above)
        boot_write_trailer_flag
          boot_write_trailer
            flash_area_align [flash]
            flash_area_erased_val [flash] (see above)
            memset [no definition] (see above)
            flash_area_write [flash] [write]
      boot_write_magic [trailer]
        boot_magic_off (see above)
        flash_area_erased_val [flash] (see above)
        flash_area_write [flash] [write] (see above)
      boot_write_image_ok [trailer] (see above)
      boot_write_swap_info [trailer]
        boot_swap_info_off (see above)
        boot_write_trailer (see above)
    flash_area_close [flash] (see above)
  printf [no definition] (see above)
  printf [no definition] (see above)
```

