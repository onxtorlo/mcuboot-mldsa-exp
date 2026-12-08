# SPDX-License-Identifier: Apache-2.0
# FOTA application: the update agent of the full update chain (ChkUp entry point).
# MCUmgr SMP over the console UART receives an image into slot1 (img_mgmt), marks it
# pending, resets; MCUboot validates and swaps; the new image confirms itself.

cmake_minimum_required(VERSION 3.20.0)

find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})
project(fota)

# Tag printed at boot to tell images apart (e.g. -DAPP_TAG=v2)
if(NOT DEFINED APP_TAG)
  set(APP_TAG v1)
endif()
target_compile_definitions(app PRIVATE APP_TAG="${APP_TAG}")
# ChkUp PoC: an image whose self test fails (it never confirms itself -> MCUboot reverts)
if(APP_SELFTEST_FAIL)
  target_compile_definitions(app PRIVATE APP_SELFTEST_FAIL=1)
endif()

target_sources(app PRIVATE src/main.c)
# img_mgmt.h includes bootutil/image.h: same include setup as the img_mgmt library
target_link_libraries(app PRIVATE MCUBOOT_BOOTUTIL)
target_sources_ifdef(CONFIG_APP_UPLOAD_PRECHECK app PRIVATE src/upload_check.c)

if(CONFIG_APP_UPLOAD_PRECHECK)
  # Expected vendor / class UUIDs, computed like imgtool --vid/--cid and MCUboot
  set(uuid_header ${ZEPHYR_BINARY_DIR}/include/generated/app_uuid_values.h)
  execute_process(
    COMMAND ${PYTHON_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/uuid_values.py
      "${CONFIG_APP_UUID_VID_NAME}" "${CONFIG_APP_UUID_CID_NAME}"
    OUTPUT_FILE ${uuid_header}
    RESULT_VARIABLE uuid_rc
  )
  if(NOT uuid_rc EQUAL 0)
    message(FATAL_ERROR "Could not compute the image UUIDs")
  endif()
endif()
