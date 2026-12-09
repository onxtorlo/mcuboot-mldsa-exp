# UFG (update flow graph) — agent + MCUboot

agent: /home/onxtorlo/secureboot/build/smpsvr_direct_xip_withrevert_callgraph
boot: /home/onxtorlo/secureboot/build/boot_rsa2048_sample_boot_mode_dxip_revert_callgraph

## Entry finder

| phase | entry | candidates (score) |
|---|---|---|
| upload | img_mgmt_upload | img_mgmt_upload(6), img_mgmt_erase(1), img_mgmt_register_group(1), img_mgmt_state_read(1), img_mgmt_state_write(1), img_mgmt_translate_error_code(1) |
| mark | img_mgmt_state_write | img_mgmt_state_write(7), img_mgmt_state_read(2) |
| reset | os_mgmt_reset | os_mgmt_reset(5), os_mgmt_reset_work_handler(5) |

## Program edges

| from | to | kind | via |
|---|---|---|---|
| agent:upload | slot1 | flash write | flash_img_buffered_write, stream_flash_buffered_write |
| agent:mark | slot1 trailer | IPC (trailer magic, swap type) | boot_set_next, boot_write_image_ok, boot_write_magic |
| agent:reset | boot:main | reset | sys_reboot |
| boot:do_boot | agent:main | jump (new image) | do_boot |
| agent:confirm | boot (next reset) | IPC (image_ok) | NOT FOUND |

UFG complete: True
new image confirms itself: False

## agent:upload (entry img_mgmt_upload, 50 functions)

```
img_mgmt_upload
  zcbor_map_decode_bulk
    memcmp [no definition]
  img_mgmt_upload_inspect
    memcmp [no definition] (see above)
    img_mgmt_get_unused_slot_area_id
      img_mgmt_slot_in_use
        img_mgmt_slot_to_image
        img_mgmt_active_slot
        img_mgmt_get_next_boot_slot
          img_mgmt_active_slot (see above)
          img_mgmt_get_opposite_slot
          img_mgmt_read_info
            img_mgmt_erased_val
              img_mgmt_flash_area_id
              flash_area_open [flash]
              flash_area_erased_val [flash]
              flash_area_close [flash]
            img_mgmt_read
              img_mgmt_flash_area_id (see above)
              flash_area_open [flash] (see above)
              flash_area_read [flash]
              flash_area_close [flash] (see above)
            memset [no definition]
            img_mgmt_find_tlvs
              img_mgmt_read (see above)
            img_mgmt_find_tlvs (see above)
            img_mgmt_read (see above)
            img_mgmt_read (see above)
          img_mgmt_read_info (see above)
          read_directxip_state
            img_mgmt_flash_area_id (see above)
            flash_area_open [flash] (see above)
            boot_read_swap_state
              boot_magic_off
                flash_area_get_size
              flash_area_read [flash] (see above)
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
          read_directxip_state (see above)
          img_mgmt_vercmp
          img_mgmt_vercmp (see above)
      img_mgmt_flash_area_id (see above)
    flash_area_open [flash] (see above)
    flash_area_close [flash] (see above)
    flash_area_close [flash] (see above)
    img_mgmt_my_version
      img_mgmt_read_info (see above)
    img_mgmt_vercmp (see above)
    img_mgmt_flash_check_empty
      flash_area_open [flash] (see above)
      img_mgmt_flash_check_empty_inner
        flash_area_erased_val [flash] (see above)
        flash_area_read [flash] (see above)
      flash_area_close [flash] (see above)
  smp_add_cmd_err
  img_mgmt_upload_good_rsp
  img_mgmt_erase_image_data
    flash_area_open [flash] (see above)
    flash_area_get_device [flash]
    flash_area_flatten [flash]
    boot_get_trailer_status_offset
    flash_area_flatten [flash] (see above)
    flash_area_close [flash] (see above)
  smp_add_cmd_err (see above)
  img_mgmt_write_image_data
    flash_img_init_id
      flash_area_open [flash] (see above)
      flash_area_get_device [flash] (see above)
      stream_flash_init [flash]
    flash_img_buffered_write [write]
      stream_flash_buffered_write [flash] [write]
      flash_area_close [flash] (see above)
  smp_add_cmd_err (see above)
  img_mgmt_upload_log
    img_mgmt_read_info (see above)
  img_mgmt_reset_upload
  img_mgmt_upload_good_rsp (see above)
```

## agent:mark (entry img_mgmt_state_write, 50 functions)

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
      img_mgmt_read
        img_mgmt_flash_area_id (see above)
        flash_area_open [flash] (see above)
        flash_area_read [flash]
        flash_area_close [flash] (see above)
      memset [no definition]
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
    img_mgmt_active_image (see above)
    img_mgmt_set_next_boot_slot_common
      img_mgmt_flash_area_id (see above)
      flash_area_open [flash] (see above)
      boot_set_next [trailer]
        boot_read_swap_state
          boot_magic_off
            flash_area_get_size
          flash_area_read [flash] (see above)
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
        boot_write_magic [trailer]
          boot_magic_off (see above)
          flash_area_erased_val [flash] (see above)
          flash_area_write [flash] [write]
        boot_write_copy_done
          boot_copy_done_off (see above)
          boot_write_trailer_flag
            boot_write_trailer
              flash_area_align [flash]
              flash_area_erased_val [flash] (see above)
              memset [no definition] (see above)
              flash_area_write [flash] [write] (see above)
        boot_write_image_ok [trailer]
          boot_image_ok_off (see above)
          boot_write_trailer_flag (see above)
      flash_area_close [flash] (see above)
  smp_add_cmd_err (see above)
  img_mgmt_state_read
    img_mgmt_take_lock (see above)
    img_mgmt_get_next_boot_slot
      img_mgmt_active_slot (see above)
      img_mgmt_get_opposite_slot
      img_mgmt_read_info (see above)
      img_mgmt_read_info (see above)
      read_directxip_state
        img_mgmt_flash_area_id (see above)
        flash_area_open [flash] (see above)
        boot_read_swap_state (see above)
        flash_area_close [flash] (see above)
      read_directxip_state (see above)
      img_mgmt_vercmp
      img_mgmt_vercmp (see above)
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

## boot (entry main, 98 functions)

```
main
  mcuboot_watchdog_setup
  mcuboot_watchdog_feed
  os_heap_init
    mbedtls_memory_buffer_alloc_init [crypto]
  boot_go
    boot_state_init
    context_boot_go
      boot_open_all_flash_areas
        flash_area_id_from_multi_image_slot
          __flash_area_ids_for_slot
          __flash_area_ids_for_slot (see above)
        flash_area_open [flash]
      boot_get_slot_usage
        boot_read_image_headers
          boot_img_hdr
          boot_read_image_header
            flash_area_read [flash]
        boot_img_hdr (see above)
        boot_check_header_valid
          boot_img_hdr (see above)
          boot_u32_safe_add
          boot_u32_safe_add (see above)
          flash_area_get_size
      boot_load_and_validate_images
        find_slot_with_highest_version
          boot_compare_version
          boot_img_hdr (see above)
          boot_img_hdr (see above)
        boot_rom_address_check
          boot_img_hdr (see above)
          boot_img_slot_off
            flash_area_get_off
        boot_select_or_erase
          boot_read_swap_state
            boot_magic_off
              flash_area_get_size (see above)
            flash_area_read [flash] (see above)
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
          flash_area_get_size (see above)
          boot_scramble_region
            boot_erase_region
              flash_area_get_size (see above)
              flash_area_get_sector
              flash_sector_get_off
              flash_area_get_sector (see above)
              flash_sector_get_off (see above)
              flash_area_get_sector (see above)
              flash_sector_get_off (see above)
              flash_sector_get_size
              flash_area_erase [flash]
              mcuboot_watchdog_feed (see above)
          boot_write_copy_done
            boot_copy_done_off (see above)
            boot_write_trailer_flag
              boot_write_trailer
                flash_area_align [flash]
                flash_area_erased_val (see above)
                memset [no definition]
                flash_area_write [flash] [write]
        boot_validate_slot
          boot_img_hdr (see above)
          boot_check_header_erased
            boot_img_hdr (see above)
            bootutil_buffer_is_erased (see above)
          boot_check_header_valid (see above)
          boot_check_image
            boot_img_hdr (see above)
            bootutil_img_validate
              bootutil_img_hash
                bootutil_sha_init
                  mbedtls_sha256_init [crypto]
                  mbedtls_sha256_starts [crypto]
                bootutil_sha_update
                  mbedtls_sha256_update [crypto]
                flash_area_read [flash] (see above)
                bootutil_sha_drop
                  mbedtls_sha256_free [crypto]
                bootutil_sha_update (see above)
                bootutil_sha_finish
                  mbedtls_sha256_finish [crypto]
                bootutil_sha_drop (see above)
              bootutil_tlv_iter_begin
                flash_area_read [flash] (see above)
                flash_area_read [flash] (see above)
              bootutil_max_image_size
                boot_swap_info_off (see above)
              bootutil_tlv_iter_next
                flash_area_read [flash] (see above)
              bootutil_tlv_iter_is_prot
              flash_area_read [flash] (see above)
              boot_fih_memequal
                memcmp [no definition] (see above)
              flash_area_read [flash] (see above)
              bootutil_find_key
                bootutil_sha_init (see above)
                bootutil_sha_update (see above)
                bootutil_sha_finish (see above)
                bootutil_sha_drop (see above)
                memcmp [no definition] (see above)
              flash_area_read [flash] (see above)
              bootutil_verify_sig
                bootutil_rsa_init
                  mbedtls_rsa_init [crypto]
                  mbedtls_rsa_set_padding [crypto]
                bootutil_rsa_parse_public_key
                  mbedtls_asn1_get_tag [crypto]
                  mbedtls_asn1_get_mpi [crypto]
                  mbedtls_asn1_get_mpi [crypto] (see above)
                  mbedtls_mpi_size [crypto]
                  mbedtls_rsa_check_pubkey [crypto]
                  mbedtls_mpi_size [crypto] (see above)
                bootutil_rsa_get_len
                  mbedtls_rsa_get_len [crypto]
                bootutil_cmp_rsasig
                  bootutil_rsa_public
                    mbedtls_rsa_public [crypto]
                  pss_mgf1
                    bootutil_sha_init (see above)
                    bootutil_sha_update (see above)
                    bootutil_sha_update (see above)
                    bootutil_sha_finish (see above)
                    bootutil_sha_drop (see above)
                  bootutil_sha_init (see above)
                  bootutil_sha_update (see above)
                  bootutil_sha_update (see above)
                  bootutil_sha_update (see above)
                  bootutil_sha_finish (see above)
                  bootutil_sha_drop (see above)
                  boot_fih_memequal (see above)
                bootutil_rsa_drop
                  mbedtls_rsa_free [crypto]
          boot_scramble_slot
            flash_area_get_size (see above)
            boot_scramble_region (see above)
      boot_add_shared_data
      print_loaded_images
      fill_rsp
        flash_area_get_device_id
        boot_img_slot_off (see above)
        boot_img_hdr (see above)
      boot_close_all_flash_areas
        flash_area_close [flash]
    boot_state_clear
  do_boot
```

## agent:confirm (entry main, 1 functions)

```
main
```

