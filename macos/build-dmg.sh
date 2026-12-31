#!/bin/bash
# BrickCode Studio - build a self-contained "BrickCode Studio.app" and a .dmg
# for Apple Silicon Macs. Run it ON a Mac (it needs hdiutil, otool, codesign).
#
#   bash macos/build-dmg.sh
#
# The app carries everything it needs: GTK4 and its libraries, libusb, the
# nqc and nbc compilers, the block editors, the font, the RCX firmware and the
# user guides. Someone who opens the .dmg does not need Homebrew.
#
# nqc and nbc are taken from ~/.local/brickcode/bin: run
# macos/install-mac.sh once first (it builds them) if they are not there.
#
# The app is signed ad hoc, not with an Apple Developer ID, so macOS asks the
# first time it is opened. The .dmg explains what to do (README inside).
set -euo pipefail

[ "$(uname -s)" = "Darwin" ] || { echo "Run this on a Mac."; exit 1; }
[ "$(uname -m)" = "arm64" ]  || { echo "This builds the Apple Silicon app; this Mac is $(uname -m)."; exit 1; }
command -v brew >/dev/null   || { echo "Install Homebrew first: https://brew.sh"; exit 1; }

HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/.." && pwd)"
SRC="$REPO/brickcode-studio"
PREFIX="$HOME/.local/brickcode"
BP="$(brew --prefix)"
VER=$(sed -n 's/.*APP_VERSION *"\([^"]*\)".*/\1/p' "$SRC/brickcode-studio.c" | head -1)
[ -n "$VER" ] || { echo "Cannot read APP_VERSION from brickcode-studio.c"; exit 1; }

OUT="$REPO/dist"
STAGE="$OUT/stage"
APP="$STAGE/BrickCode Studio.app"
DMG="$OUT/BrickCode-Studio-$VER-arm64.dmg"

step() { printf '\n==> %s\n' "$*"; }
die()  { printf '\nERROR: %s\n' "$*" >&2; exit 1; }

step "1/8 Tools"
brew install gtk4 libusb fontconfig pkg-config dylibbundler adwaita-icon-theme librsvg >/dev/null
for t in nqc nbc; do
  [ -x "$PREFIX/bin/$t" ] || die "$PREFIX/bin/$t is missing. Run: bash macos/install-mac.sh"
done
for f in NBCCommon.h NXCDefs.h NXTDefs.h; do
  [ -f "$PREFIX/share/brickcode/nbc/$f" ] || die "nbc header $f is missing. Run: bash macos/install-mac.sh"
done

# nqc and nbc must not lean on Homebrew: the Mac that opens the .dmg has none.
for t in nqc nbc; do
  if otool -L "$PREFIX/bin/$t" | tail -n +2 | grep -Ev '^[[:space:]]*(/usr/lib/|/System/)' | grep -q .; then
    otool -L "$PREFIX/bin/$t"
    die "$t links to something outside macOS. Rebuild it: bash macos/install-mac.sh --full"
  fi
done

step "2/8 Compile the app"
[ -d "$STAGE" ] && chmod -R u+w "$STAGE"
rm -rf "$STAGE"; mkdir -p "$STAGE"
BUILD="$OUT/build"; mkdir -p "$BUILD"
# No BLOCKS_DIR: the launcher below points the app at its own folders with
# BRICKCODE_BLOCKS / _FONTS / _DOCS / _FIRMWARE / _BIN.
cc -O2 \
   $(pkg-config --cflags gtk4 libusb-1.0 fontconfig) \
   -o "$BUILD/brickcode-studio" "$SRC/brickcode-studio.c" "$SRC/macfont.c" \
   $(pkg-config --libs gtk4 libusb-1.0 fontconfig) \
   -framework CoreText -framework CoreFoundation -lm

step "3/8 Lay out the bundle"
C="$APP/Contents"; R="$C/Resources"
mkdir -p "$C/MacOS" "$C/Frameworks" "$R/bin" "$R/share/brickcode/nbc" \
         "$R/share/brickcode-studio"/{blocks,fonts,docs,firmware} "$R/etc"
cp "$BUILD/brickcode-studio"        "$C/MacOS/brickcode-studio-bin"
cp "$PREFIX/bin/nqc" "$PREFIX/bin/nbc" "$R/bin/"
cp "$PREFIX/share/brickcode/nbc/"*.h "$R/share/brickcode/nbc/"
cp "$REPO/blocks/brickcode-blocks.html" "$REPO/blocks/brickcode-blocks-rcx.html" \
   "$REPO/blocks/brickcode-blocks-nxt.html" "$REPO/blocks/brickcode-blocks-spy.html" "$REPO/pybricks/pybricks-blocks.html" \
   "$REPO/pybricks/inventor-blocks.html" "$REPO/pybricks/spike-blocks.html" \
   "$REPO/pybricks/technic-blocks.html" "$REPO/pybricks/boost-blocks.html" \
   "$REPO/pybricks/essential-blocks.html" \
   "$REPO/pybricks/city-blocks.html" "$REPO/wedo/wedo-blocks.html" "$REPO/movehub/movehub-blocks.html" "$REPO/duplo/duplo-control.html" \
   "$R/share/brickcode-studio/blocks/"
cp "$SRC/Orbitron-ExtraBold.ttf" "$SRC/Orbitron-OFL.txt" "$R/share/brickcode-studio/fonts/"
cp "$REPO/docs/"USER_GUIDE.*.md "$R/share/brickcode-studio/docs/"
cp "$REPO/firmware/"*.lgo "$R/share/brickcode-studio/firmware/"
# the extra firmware images (fast*.lgo ...) that install-mac.sh keeps
for f in "$PREFIX/share/firmware/"*.lgo; do
  [ -f "$f" ] || continue
  [ -e "$R/share/brickcode-studio/firmware/$(basename "$f")" ] || cp "$f" "$R/share/brickcode-studio/firmware/"
done
cp "$REPO/LICENSE" "$R/LICENSE.txt"
cat > "$R/THIRD-PARTY.txt" <<'TP'
BrickCode Studio is MIT licensed (LICENSE.txt). It ships with, and runs:

  nqc    Not Quite C, by Dave Baum              Mozilla Public License 1.0
  nbc    Next Byte Codes compiler, by John Hansen  Mozilla Public License
  GTK 4, GLib, Pango, Cairo, GdkPixbuf, HarfBuzz, libepoxy, fontconfig ...
         the GTK project and others              LGPL 2.1 or later and similar
  libusb libusb contributors                     LGPL 2.1 or later
  Blockly Google, Apache License 2.0 (inside the block editors)
  Orbitron font  Matt McInerney                  SIL Open Font License

Sources: https://github.com/JimBolanos/brickcode-studio-apple-linux
Not affiliated with or endorsed by the LEGO Group.
TP

step "4/8 Fonts, icons, settings schemas and image loaders"
# fontconfig: a small config of our own; the compiled-in Homebrew one will not
# exist on the other Mac.
cat > "$R/etc/fonts.conf" <<'FC'
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
  <dir>/System/Library/Fonts</dir>
  <dir>/Library/Fonts</dir>
  <dir>~/Library/Fonts</dir>
  <cachedir prefix="xdg">fontconfig</cachedir>
</fontconfig>
FC

# GTK settings schemas (compiled for the bundle)
mkdir -p "$R/share/glib-2.0/schemas"
cp "$BP"/share/glib-2.0/schemas/*.xml "$R/share/glib-2.0/schemas/" 2>/dev/null || true
cp "$BP"/share/glib-2.0/schemas/*.override "$R/share/glib-2.0/schemas/" 2>/dev/null || true
"$BP/bin/glib-compile-schemas" "$R/share/glib-2.0/schemas"

# icon themes (-L: Homebrew fills them with links into its Cellar; copy the files)
mkdir -p "$R/share/icons"
for t in Adwaita hicolor; do
  if [ -d "$BP/share/icons/$t" ]; then cp -RL "$BP/share/icons/$t" "$R/share/icons/"; fi
done

# gdk-pixbuf loaders (symbolic icons are SVG, which needs librsvg's loader)
PBV="$(ls "$BP/lib/gdk-pixbuf-2.0" 2>/dev/null | head -1 || true)"
PB_DIR="$BP/lib/gdk-pixbuf-2.0/$PBV"
LOADERS=()
if [ -n "$PBV" ] && [ -d "$PB_DIR/loaders" ]; then
  mkdir -p "$R/lib/gdk-pixbuf-2.0/$PBV/loaders"
  cp -f "$PB_DIR"/loaders/*.so "$R/lib/gdk-pixbuf-2.0/$PBV/loaders/"
  # librsvg's loader lives in its own formula
  RSVG_LOADER="$(brew --prefix librsvg)/lib/gdk-pixbuf-2.0/$PBV/loaders/libpixbufloader_svg.so"
  if [ -f "$RSVG_LOADER" ]; then cp -f "$RSVG_LOADER" "$R/lib/gdk-pixbuf-2.0/$PBV/loaders/"; fi
  while IFS= read -r f; do LOADERS+=("$f"); done < <(ls "$R/lib/gdk-pixbuf-2.0/$PBV/loaders/"*.so)

  # The loaders list (loaders.cache) is made NOW, from Homebrew's untouched
  # loaders: once dylibbundler has rewritten the copies they only load from
  # inside the bundle. Paths in it are made relative to the app.
  ORIG=()
  for f in "$PB_DIR"/loaders/*.so; do ORIG+=("$f"); done
  if [ -f "$RSVG_LOADER" ] && [ ! -e "$PB_DIR/loaders/$(basename "$RSVG_LOADER")" ]; then ORIG+=("$RSVG_LOADER"); fi
  "$BP/bin/gdk-pixbuf-query-loaders" "${ORIG[@]}" > "$BUILD/loaders.raw"
  sed 's|"[^"]*/\([^/"]*\.so\)"|"@executable_path/../Resources/lib/gdk-pixbuf-2.0/'"$PBV"'/loaders/\1"|' \
      "$BUILD/loaders.raw" > "$R/lib/gdk-pixbuf-2.0/$PBV/loaders.cache"
  grep -q '@executable_path' "$R/lib/gdk-pixbuf-2.0/$PBV/loaders.cache" || die "could not write loaders.cache"
fi

# Homebrew installs its files read-only; dylibbundler and codesign must write.
chmod -R u+w "$APP"

step "5/8 Pull in the libraries (dylibbundler)"
# librsvg's loader finds its library through @rpath: tell dylibbundler where to look.
ARGS=(-od -b -s "$BP/lib" -s "$(brew --prefix librsvg)/lib" -x "$C/MacOS/brickcode-studio-bin")
for f in ${LOADERS[@]+"${LOADERS[@]}"}; do ARGS+=(-x "$f"); done
dylibbundler "${ARGS[@]}" -d "$C/Frameworks" -p "@executable_path/../Frameworks/" | grep -E "WARNING|ERROR|rror" || true

# The image loaders: give each one an id inside the bundle, and turn any
# @rpath dependency (librsvg's loader uses one) into a path inside Frameworks.
for f in ${LOADERS[@]+"${LOADERS[@]}"}; do
  install_name_tool -id "@executable_path/../Resources/lib/gdk-pixbuf-2.0/$PBV/loaders/$(basename "$f")" "$f" 2>/dev/null
  for dep in $(otool -L "$f" | tail -n +2 | awk '{print $1}' | grep '^@rpath/' || true); do
    if [ -f "$C/Frameworks/$(basename "$dep")" ]; then
      install_name_tool -change "$dep" "@executable_path/../Frameworks/$(basename "$dep")" "$f" 2>/dev/null
    fi
  done
done

step "6/8 Launcher, icon, Info.plist"
cat > "$C/MacOS/BrickCodeStudio" <<'LAUNCH'
#!/bin/bash
# Starts BrickCode Studio with everything pointed at this bundle.
HERE="$(cd "$(dirname "$0")" && pwd)"
R="$HERE/../Resources"
export BRICKCODE_BIN="$R/bin"
export BRICKCODE_BLOCKS="$R/share/brickcode-studio/blocks"
export BRICKCODE_FONTS="$R/share/brickcode-studio/fonts"
export BRICKCODE_DOCS="$R/share/brickcode-studio/docs"
export BRICKCODE_FIRMWARE="$R/share/brickcode-studio/firmware"
export XDG_DATA_DIRS="$R/share:/usr/local/share:/usr/share"
export GSETTINGS_SCHEMA_DIR="$R/share/glib-2.0/schemas"
export FONTCONFIG_FILE="$R/etc/fonts.conf"
PB="$(ls -d "$R"/lib/gdk-pixbuf-2.0/*/loaders.cache 2>/dev/null | head -1)"
[ -n "$PB" ] && export GDK_PIXBUF_MODULE_FILE="$PB"
export PATH="$R/bin:/usr/bin:/bin:/usr/sbin:/sbin"
exec "$HERE/brickcode-studio-bin" "$@"
LAUNCH
chmod +x "$C/MacOS/BrickCodeStudio"

ICONSET="$BUILD/AppIcon.iconset"; rm -rf "$ICONSET"; mkdir -p "$ICONSET"
SRCPNG="$SRC/icon-512.png"
mk() { sips -z "$1" "$1" "$SRCPNG" --out "$ICONSET/$2" >/dev/null; }
mk 16 icon_16x16.png;   mk 32 icon_16x16@2x.png
mk 32 icon_32x32.png;   mk 64 icon_32x32@2x.png
mk 128 icon_128x128.png; mk 256 icon_128x128@2x.png
mk 256 icon_256x256.png; mk 512 icon_256x256@2x.png
cp "$SRCPNG" "$ICONSET/icon_512x512.png"
iconutil -c icns "$ICONSET" -o "$R/AppIcon.icns"

# The Homebrew libraries inside were built for the macOS of the day, and will
# not load on anything older. Say so in the bundle instead of promising 13.
MINOS=$(find "$APP" -type f | while IFS= read -r f; do
  file "$f" | grep -q 'Mach-O' && otool -l "$f" | awk '/minos/{print $2; exit}'
  true
done | sort -t. -k1,1n -k2,2n | tail -1)
MINOS="${MINOS:-13.0}"
echo "   needs macOS $MINOS or newer (set by the bundled libraries)"
cat > "$C/Info.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleName</key><string>BrickCode Studio</string>
  <key>CFBundleDisplayName</key><string>BrickCode Studio</string>
  <key>CFBundleIconFile</key><string>AppIcon</string>
  <key>CFBundleExecutable</key><string>BrickCodeStudio</string>
  <key>CFBundleIdentifier</key><string>org.brickcode.Studio</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleShortVersionString</key><string>$VER</string>
  <key>CFBundleVersion</key><string>$VER</string>
  <key>LSMinimumSystemVersion</key><string>$MINOS</string>
  <key>LSApplicationCategoryType</key><string>public.app-category.developer-tools</string>
  <key>NSHighResolutionCapable</key><true/>
</dict></plist>
PLIST
plutil -lint "$C/Info.plist" >/dev/null || die "Info.plist is not valid"

step "7/8 Check nothing still points at Homebrew, then sign"
BAD=0
while IFS= read -r f; do
  if file "$f" | grep -q 'Mach-O'; then
    if otool -L "$f" | tail -n +2 | awk '{print $1}' | grep -E '^(/opt/homebrew|/usr/local|@rpath)' ; then
      echo "   ^ in $f"; BAD=1
    fi
  fi
done < <(find "$APP" -type f)
[ $BAD -eq 0 ] || die "some files still depend on Homebrew (see above)"

# ad-hoc signature, inside out (Apple Silicon refuses to run unsigned code)
find "$APP" -type f \( -name '*.dylib' -o -name '*.so' \) -exec codesign --force -s - {} \; 2>/dev/null
for f in "$R/bin/nqc" "$R/bin/nbc" "$C/MacOS/brickcode-studio-bin"; do codesign --force -s - "$f"; done
codesign --force -s - "$APP"
if find "$APP" -type l ! -exec test -e {} \; -print | grep -q .; then
  find "$APP" -type l ! -exec test -e {} \; -print | head
  die "the bundle has links that point nowhere (above)"
fi
codesign --verify --deep --strict "$APP" || die "the signature does not verify"
echo "   signature OK (ad hoc)"

# Does it start without Homebrew's help? --help prints and exits.
if ! env -i HOME="$HOME" PATH="/usr/bin:/bin" "$C/MacOS/BrickCodeStudio" --help >/dev/null 2>&1; then
  die "the app does not start. Run it by hand to see why: \"$C/MacOS/BrickCodeStudio\""
fi
echo "   starts OK"

step "8/8 Disk image"
cat > "$STAGE/READ ME FIRST.txt" <<RM
BrickCode Studio $VER - Apple Silicon (M1 and later), macOS $MINOS or newer

1. Drag "BrickCode Studio" onto the Applications folder.
2. Open it from Applications.

The first time, macOS may say it cannot check the app for malware: this app
is not signed with a paid Apple Developer ID. To open it anyway:

  macOS 15 and later: try to open it once, then go to
     System Settings > Privacy & Security, scroll down and press "Open Anyway".
  macOS 13 and 14:   right-click the app > Open > Open.

Or, in Terminal, once:
     xattr -dr com.apple.quarantine "/Applications/BrickCode Studio.app"

You do not need Homebrew, nqc or nbc: they are inside the app.
Plug the USB IR tower (RCX / Scout) or the NXT in before pressing Download.

Source, issues and guides:
https://github.com/JimBolanos/brickcode-studio-apple-linux
RM
ln -s /Applications "$STAGE/Applications"
rm -f "$DMG"
hdiutil create -volname "BrickCode Studio $VER" -srcfolder "$STAGE" -ov -format UDZO -fs HFS+ "$DMG" >/dev/null
hdiutil verify "$DMG" >/dev/null && echo "   dmg verified"

echo
echo "Done:  $DMG   ($(du -h "$DMG" | cut -f1))"
echo "Test it like a user would: open the .dmg, drag the app to Applications, start it,"
echo "then plug in a tower or an NXT and press Download."
