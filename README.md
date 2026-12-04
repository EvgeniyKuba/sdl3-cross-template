# cpp-sdl-cross

Personal C++17 / SDL3 cross-platform template (Linux, Windows, Web, Android).
Tested on Manjaro Linux.

## Build & Run

SDL3 is fetched automatically via CMake `FetchContent`.

```bash
# Linux
python build.py linux --run

# Windows (cross-compile via MinGW)
python build.py win

# Web (Emscripten)
python build.py web --run

# Android (build APK & install via ADB)
python build.py android --run
```

Add `--release` to any command for a Release build (default is Debug). Outputs go to `build/<platform>/<debug|release>/`.

## Notes

- **Manjaro / Arch packages used:** `cmake`, `python`, `mingw-w64-gcc`, `emscripten`, `android-tools` (+ Android SDK/NDK).
- **New project:** rename `project(app CXX)` in `CMakeLists.txt` and `applicationId` in `android/app/build.gradle`.
- Put code in `src/` and assets in `data/`.
