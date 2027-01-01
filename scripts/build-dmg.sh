#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ "$(uname -s)" != Darwin ]]; then echo 'This build requires macOS with Xcode Command Line Tools.' >&2; exit 1; fi
VERSION=$(/usr/libexec/PlistBuddy -c 'Print CFBundleShortVersionString' Info.plist)
BUILD="$PWD/build"
DIST="$PWD/dist"
APP="$BUILD/Paint.app"
rm -rf "$BUILD"; mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources/Web" "$DIST"
cp Info.plist "$APP/Contents/Info.plist"
cp Web/index.html Web/style.css Web/app.js Web/icon.svg "$APP/Contents/Resources/Web/"
mkdir -p "$BUILD/Paint.iconset"
for size in 16 32 128 256 512; do
  sips -z "$size" "$size" Web/icon.png --out "$BUILD/Paint.iconset/icon_${size}x${size}.png" >/dev/null
  twice=$((size*2)); sips -z "$twice" "$twice" Web/icon.png --out "$BUILD/Paint.iconset/icon_${size}x${size}@2x.png" >/dev/null
done
iconutil -c icns "$BUILD/Paint.iconset" -o "$APP/Contents/Resources/Paint.icns"
SDK=$(xcrun --sdk macosx --show-sdk-path)
for arch in arm64 x86_64; do
  xcrun swiftc -O -sdk "$SDK" -target "$arch-apple-macos13.0" -framework AppKit -framework WebKit -framework UniformTypeIdentifiers Sources/main.swift -o "$BUILD/Paint-$arch"
done
lipo -create "$BUILD/Paint-arm64" "$BUILD/Paint-x86_64" -output "$APP/Contents/MacOS/Paint"
chmod +x "$APP/Contents/MacOS/Paint"
if [[ -n "${SIGN_IDENTITY:-}" ]]; then
  codesign --force --options runtime --timestamp --sign "$SIGN_IDENTITY" "$APP"
else
  codesign --force --sign - "$APP"
fi
codesign --verify --strict --verbose=2 "$APP"
mkdir -p "$BUILD/staging"; ditto "$APP" "$BUILD/staging/Paint.app"; ln -s /Applications "$BUILD/staging/Applications"
DMG="$DIST/Paint-macOS-v${VERSION}-universal.dmg"
rm -f "$DMG"
hdiutil create -volname "Paint for macOS" -srcfolder "$BUILD/staging" -format UDZO -ov "$DMG"
if [[ -n "${SIGN_IDENTITY:-}" ]]; then codesign --force --timestamp --sign "$SIGN_IDENTITY" "$DMG"; fi
if [[ -n "${NOTARY_PROFILE:-}" ]]; then
  xcrun notarytool submit "$DMG" --keychain-profile "$NOTARY_PROFILE" --wait
  xcrun stapler staple "$DMG"
fi
hdiutil verify "$DMG"
(cd "$DIST" && shasum -a 256 "$(basename "$DMG")" > "$(basename "$DMG").sha256")
echo "Created $DMG"
