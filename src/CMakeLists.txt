if(WIN32)
    # VirtualAlloc2 and MapViewOfFile3 require Windows 10 version 1803.
    add_compile_definitions(_WIN32_WINNT=0x0A00 NTDDI_VERSION=NTDDI_WIN10_RS4)
    set(platform_dir platform/windows)
    set(hash_library bcrypt)
else()
    find_package(OpenSSL REQUIRED COMPONENTS Crypto)
    find_package(Fontconfig REQUIRED)
    find_package(Freetype REQUIRED)
    find_package(Threads REQUIRED)
    set(platform_dir platform/linux)
    set(hash_library OpenSSL::Crypto)
endif()

add_library(arm_interpreter STATIC
    cpu/interpreter/core.cpp
    cpu/interpreter/arm.cpp
    cpu/interpreter/thumb.cpp
    cpu/interpreter/vfp.cpp)
target_include_directories(arm_interpreter PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}")
target_link_libraries(arm_interpreter PRIVATE key3ds_abi)
add_executable(key3ds
    app/main.cpp
    audio/dsp_hle.cpp
    common/log.cpp
    cpu/dispatch.cpp
    cpu/game_code.cpp
    frontend/osd.cpp
    frontend/sdl.cpp
    frontend/settings.cpp
    game/trio.cpp
    hle/apt.cpp
    hle/cecd.cpp
    hle/cfg.cpp
    hle/dsp.cpp
    hle/err.cpp
    hle/frd.cpp
    hle/fs.cpp
    hle/save_store.cpp
    hle/gsp.cpp
    hle/hid.cpp
    hle/offline.cpp
    hle/ptm.cpp
    hle/service.cpp
    hle/shared_font.cpp
    hle/soc.cpp
    hle/srv.cpp
    hle/stubs.cpp
    hle/uds.cpp
    hle/y2r.cpp
    kernel/kernel.cpp
    kernel/svc.cpp
    loader/dump.cpp
    loader/level5.cpp
    loader/loader.cpp
    loader/mods.cpp
    memory/memory.cpp
    net/air.cpp
    net/offline.cpp
    net/relay.cpp
    platform/platform.cpp
    ${platform_dir}/font.cpp
    ${platform_dir}/sha256.cpp
    video/gpu/gpu.cpp
    video/lighting.cpp
    video/pica.cpp
    video/raster.cpp
    video/shader.cpp
    video/texture.cpp
    video/transfer.cpp
    video/upscale.cpp
    video/widescreen.cpp
)
target_include_directories(key3ds PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}")
target_link_libraries(key3ds PRIVATE imgui_sdl arm_ops key3ds_abi arm_interpreter SDL3::SDL3-shared
    nlohmann_json::nlohmann_json ${hash_library})
set_target_properties(key3ds PROPERTIES OUTPUT_NAME "SOS-TOT" RUNTIME_OUTPUT_DIRECTORY "${KEY3DS_BIN_DIR}")
if(WIN32)
    target_sources(key3ds PRIVATE app/icon.rc)
    set_source_files_properties(app/icon.rc PROPERTIES OBJECT_DEPENDS "${CMAKE_CURRENT_SOURCE_DIR}/app/SOS-TOT.ico")
    target_link_libraries(key3ds PRIVATE ws2_32 gdi32 onecore)
    target_compile_definitions(key3ds PRIVATE NOMINMAX WIN32_LEAN_AND_MEAN _CRT_SECURE_NO_WARNINGS)
    target_compile_options(key3ds PRIVATE "$<$<COMPILE_LANGUAGE:CXX>:-g;-gcodeview>")
    target_link_options(key3ds PRIVATE -municode -Wl,--stack,16777216 -Wl,--pdb=SOS-TOT.pdb)
    add_custom_command(TARGET key3ds POST_BUILD
        COMMAND ${CMAKE_COMMAND} -E copy_if_different "$<TARGET_FILE:SDL3::SDL3-shared>" "$<TARGET_FILE_DIR:key3ds>"
        VERBATIM)
else()
    target_link_libraries(key3ds PRIVATE Fontconfig::Fontconfig Freetype::Freetype Threads::Threads)
    set_target_properties(key3ds PROPERTIES BUILD_WITH_INSTALL_RPATH ON INSTALL_RPATH "$ORIGIN")
    add_custom_command(TARGET key3ds POST_BUILD
        COMMAND ${CMAKE_COMMAND} -E copy_if_different "$<TARGET_FILE:SDL3::SDL3-shared>"
                "$<TARGET_FILE_DIR:key3ds>/libSDL3.so.0"
        VERBATIM)
    configure_file("${KEY_TOOLS}/sdl3-src/LICENSE.txt" "${KEY3DS_BIN_DIR}/SDL3-LICENSE.txt" COPYONLY)
endif()
