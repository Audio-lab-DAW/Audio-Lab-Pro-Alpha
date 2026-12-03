#!/bin/bash
# task PF P7 (H37, lane O): builds the two Quick Look extensions of the Mac app into desktop/bin/ (FortuanThumb.appex: the Finder thumbnail,
# FortuanPreview.appex: the space-bar preview). scripts/afterPack.js puts them in Contents/PlugIns and signs them with the sandbox entitlement.
# Needs only swiftc (Xcode command line tools). Nothing else in the app depends on them: a failed build leaves the app without them.
# usage (from desktop/): bash scripts/build-mac-thumb.sh [arch: arm64]
set -euo pipefail
cd "$(dirname "$0")/.."
ARCH="${1:-arm64}"; SRC=native/pf-thumb/mac; V=$(node -p "require('./package.json').version")
mkdir -p bin
build() {   # name, plist, sources..., frameworks
  local N="$1" P="$2"; shift 2
  local A="bin/$N.appex"; rm -rf "$A"; mkdir -p "$A/Contents/MacOS"
  sed "s/@VERSION@/$V/g" "$SRC/$P" > "$A/Contents/Info.plist"
  swiftc -O -target "$ARCH-apple-macos12" -application-extension -parse-as-library -module-name "$N" "$@" \
    -Xlinker -e -Xlinker _NSExtensionMain -lz -o "$A/Contents/MacOS/$N"
  plutil -lint "$A/Contents/Info.plist"
  codesign --force --sign - --entitlements "$SRC/ext.entitlements" "$A"
  file "$A/Contents/MacOS/$N"
}
build FortuanThumb thumb.plist "$SRC/PFZip.swift" "$SRC/ThumbnailProvider.swift" -framework QuickLookThumbnailing -framework AppKit
build FortuanPreview preview.plist "$SRC/PFZip.swift" "$SRC/PreviewProvider.swift" -framework QuickLookUI -framework UniformTypeIdentifiers
echo "pf-thumb: bin/FortuanThumb.appex and bin/FortuanPreview.appex ($ARCH, $V)"
