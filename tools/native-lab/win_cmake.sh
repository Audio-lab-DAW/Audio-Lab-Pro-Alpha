# task NB win-cmake (5 Dec): configure 421Brain on GitHub's Windows machine whichever Visual Studio its image has.
# Native build 79 (and 80's Windows job) stopped at CMake's configure step on windows-2025: the image's Visual Studio
# changes over time (2022 -> 2026), and a fixed '-G "Visual Studio 17 2022"' fails when that one is gone.
# Usage (bash, after '. tools/native-lab/win_cmake.sh'):
#   al_win_cmake <source dir> <build dir> <log file> [more cmake arguments...]
# Tries the newest Visual Studio first (CMake's own default pick), then "Visual Studio 18 2026", then
# "Visual Studio 17 2022", each with -A x64 -T ClangCL; the build folder is cleared between tries. The chosen
# generator is said once (and in the run summary); when every try fails it prints the versions found and each log's end.
al_win_cmake() {
  local src="$1" bld="$2" log="$3"; shift 3
  local g tried="" n=0
  for g in "" "Visual Studio 18 2026" "Visual Studio 17 2022"; do
    n=$((n+1)); rm -rf "$bld"
    if [ -z "$g" ]; then
      cmake -S "$src" -B "$bld" -A x64 -T ClangCL "$@" > "$log.$n" 2>&1
    else
      cmake -S "$src" -B "$bld" -G "$g" -A x64 -T ClangCL "$@" > "$log.$n" 2>&1
    fi
    if [ $? -eq 0 ]; then
      cp "$log.$n" "$log"
      local used; used=$(grep -m1 -oE 'Visual Studio [0-9]+ [0-9]+' "$bld/CMakeCache.txt" 2>/dev/null || echo "${g:-default}")
      echo "windows cmake: configured with ${used} (try $n)"
      [ -n "$GITHUB_STEP_SUMMARY" ] && echo "windows cmake: ${used} (try $n)" >> "$GITHUB_STEP_SUMMARY"
      return 0
    fi
    tried="$tried [${g:-default}]"
  done
  echo "::error title=windows cmake::configure failed with every Visual Studio generator:$tried"
  cmake --version | head -1
  local vsw="/c/Program Files (x86)/Microsoft Visual Studio/Installer/vswhere.exe"
  [ -x "$vsw" ] && "$vsw" -all -format text 2>/dev/null | grep -E 'displayName|installationVersion|installationPath' | head -12
  for i in 1 2 3; do [ -f "$log.$i" ] && { echo "--- try $i"; tail -25 "$log.$i"; }; done
  return 1
}
