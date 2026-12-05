# Amend Zephyr's own drivers/display library. zephyr_library_amend() would name it after this
# folder's path from the module root, which is the repo root (keyboard/drivers/display), so name it here.
zephyr_library_get_current_dir_lib_name(${ZEPHYR_CURRENT_MODULE_DIR}/keyboard lib_name)
set(ZEPHYR_CURRENT_LIBRARY ${lib_name})
set_source_files_properties(
        ${ZEPHYR_BASE}/drivers/display/display_st7789v.c
        TARGET_DIRECTORY ${lib_name}
        PROPERTIES HEADER_FILE_ONLY ON)
zephyr_library_sources(display_st7789v.c)