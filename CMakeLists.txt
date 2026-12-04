cmake_minimum_required(VERSION 3.21)
project(app CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

file(GLOB_RECURSE SOURCES CONFIGURE_DEPENDS "${CMAKE_CURRENT_SOURCE_DIR}/src/*.cpp")

if(ANDROID)
    add_library(main SHARED ${SOURCES})
    set(APP_TARGET main)
else()
    add_executable(${PROJECT_NAME} ${SOURCES})
    set(APP_TARGET ${PROJECT_NAME})
endif()

include(FetchContent)

if(ANDROID)
    set(SDL_SHARED ON CACHE BOOL "" FORCE)
    set(SDL_STATIC OFF CACHE BOOL "" FORCE)
else()
    set(SDL_SHARED OFF CACHE BOOL "" FORCE)
    set(SDL_STATIC ON CACHE BOOL "" FORCE)
endif()
set(SDL_TEST_LIBRARY OFF CACHE BOOL "" FORCE)

FetchContent_Declare(
    SDL3
    GIT_REPOSITORY https://github.com/libsdl-org/SDL
    GIT_TAG release-3.2.8
    GIT_SHALLOW TRUE
)
FetchContent_MakeAvailable(SDL3)

target_link_libraries(${APP_TARGET} PRIVATE SDL3::SDL3)
target_include_directories(${APP_TARGET} PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}/src")

if(EMSCRIPTEN)
    set_target_properties(${APP_TARGET} PROPERTIES SUFFIX ".html")
    if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/data")
        target_link_options(${APP_TARGET} PRIVATE "--preload-file" "${CMAKE_CURRENT_SOURCE_DIR}/data@/data")
    endif()

elseif(WIN32)
    set_target_properties(${APP_TARGET} PROPERTIES WIN32_EXECUTABLE TRUE)
    if(MINGW)
        target_link_options(${APP_TARGET} PRIVATE "-static" "-static-libgcc" "-static-libstdc++")
    endif()
endif()

if(NOT EMSCRIPTEN AND NOT ANDROID AND EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/data")
    add_custom_command(TARGET ${APP_TARGET} POST_BUILD
        COMMAND ${CMAKE_COMMAND} -E copy_directory
        "${CMAKE_CURRENT_SOURCE_DIR}/data"
        "$<TARGET_FILE_DIR:${APP_TARGET}>/data"
    )
endif()