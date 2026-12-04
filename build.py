import os
import sys
import subprocess
import argparse
import shutil

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
BUILD_ROOT = os.path.join(ROOT_DIR, "build")

def run(cmd, cwd=ROOT_DIR):
    print(f"\n>>> {' '.join(cmd)}")
    subprocess.run(cmd, cwd=cwd, check=True)

def build_linux(build_type="Debug", run_after=False):
    build_dir = os.path.join(BUILD_ROOT, "linux", build_type.lower())
    run(["cmake", "-B", build_dir, f"-DCMAKE_BUILD_TYPE={build_type}"])
    run(["cmake", "--build", build_dir, "-j"])
    if run_after:
        run([os.path.join(build_dir, "app")])

def build_win(build_type="Debug"):
    build_dir = os.path.join(BUILD_ROOT, "win", build_type.lower())
    if os.name != "nt":
        toolchain = shutil.which("x86_64-w64-mingw32-cmake")
        if toolchain:
            run([toolchain, "-B", build_dir, f"-DCMAKE_BUILD_TYPE={build_type}"])
        else:
            run([
                "cmake", "-B", build_dir,
                "-DCMAKE_SYSTEM_NAME=Windows",
                "-DCMAKE_C_COMPILER=x86_64-w64-mingw32-gcc",
                "-DCMAKE_CXX_COMPILER=x86_64-w64-mingw32-g++",
                f"-DCMAKE_BUILD_TYPE={build_type}"
            ])
    else:
        run(["cmake", "-B", build_dir, f"-DCMAKE_BUILD_TYPE={build_type}"])
    run(["cmake", "--build", build_dir, "-j"])

def build_web(build_type="Debug", run_after=False):
    build_dir = os.path.join(BUILD_ROOT, "web", build_type.lower())
    emcmake = shutil.which("emcmake")
    if not emcmake:
        sys.exit("Error: emcmake not found. Activate emsdk first (source emsdk_env.sh).")
    run([emcmake, "cmake", "-B", build_dir, f"-DCMAKE_BUILD_TYPE={build_type}"])
    run(["cmake", "--build", build_dir, "-j"])
    if run_after:
        emrun = shutil.which("emrun")
        if emrun:
            run([emrun, os.path.join(build_dir, "app.html")])

def build_android(build_type="Debug", run_after=False):
    android_dir = os.path.join(ROOT_DIR, "android")
    gradlew = os.path.join(android_dir, "gradlew.bat" if os.name == "nt" else "gradlew")
    
    task = "assembleRelease" if build_type == "Release" else "assembleDebug"
    run([gradlew, task], cwd=android_dir)
    
    # Copy the resulting APK into the unified build/android/<type>/ directory
    variant = build_type.lower()
    src_apk_dir = os.path.join(android_dir, "app", "build", "outputs", "apk", variant)
    out_dir = os.path.join(BUILD_ROOT, "android", variant)
    os.makedirs(out_dir, exist_ok=True)
    
    apk_name = f"app-{variant}.apk" if build_type == "Debug" else f"app-{variant}-unsigned.apk"
    src_apk = os.path.join(src_apk_dir, apk_name)
    
    # Fallback in case release APK is signed
    if not os.path.exists(src_apk) and build_type == "Release":
        src_apk = os.path.join(src_apk_dir, "app-release.apk")
        
    dst_apk = os.path.join(out_dir, os.path.basename(src_apk))
    if os.path.exists(src_apk):
        shutil.copy2(src_apk, dst_apk)
        print(f"Copied APK to: {dst_apk}")
        if run_after:
            run(["adb", "install", "-r", dst_apk])

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="SDL3 Cross-Platform Build Script")
    parser.add_argument("platform", choices=["linux", "win", "web", "android"], help="Target platform")
    parser.add_argument("--release", action="store_true", help="Build in Release mode (default is Debug)")
    parser.add_argument("--run", action="store_true", help="Run or deploy to device after building")
    args = parser.parse_args()

    build_type = "Release" if args.release else "Debug"

    if args.platform == "linux":
        build_linux(build_type, args.run)
    elif args.platform == "win":
        build_win(build_type)
    elif args.platform == "web":
        build_web(build_type, args.run)
    elif args.platform == "android":
        build_android(build_type, args.run)