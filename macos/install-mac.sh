#!/bin/bash
# BrickCode Studio - macOS (Apple Silicon) installer.
# Builds nqc, nbc (compile-only) and the app from source. No sudo.
# Everything goes to ~/.local/brickcode and ~/Applications.
set -e

PREFIX="$HOME/.local/brickcode"
SRC="$(cd "$(dirname "$0")/.." && pwd)/brickcode-studio"
FW="$(cd "$(dirname "$0")/.." && pwd)/firmware"
WORK="$HOME/.cache/brickcode-build"
mkdir -p "$PREFIX/bin" "$PREFIX/share/brickcode/nbc" "$PREFIX/share/firmware" "$WORK"

command -v brew >/dev/null || { echo "Install Homebrew first: https://brew.sh"; exit 1; }
[ -f "$SRC/brickcode-studio.c" ] || { echo "Cannot find $SRC/brickcode-studio.c"; exit 1; }

echo "==> 1/4 Homebrew packages"
brew install gtk4 libusb fontconfig pkg-config fpc bison flex

# macOS yacc/flex are Xcode stubs: use Homebrew's bison/flex through a shim
mkdir -p "$WORK/shims"
printf '#!/bin/sh\nexec "%s/bin/bison" -y "$@"\n' "$(brew --prefix bison)" > "$WORK/shims/yacc"
chmod +x "$WORK/shims/yacc"
export PATH="$WORK/shims:$(brew --prefix flex)/bin:$(brew --prefix bison)/bin:$PATH"

# nqc and nbc are third-party and change about never, but building them from
# scratch takes minutes. Once installed they are left alone, so re-running this
# after changing the app itself is quick. --full rebuilds them anyway.
FULL=""
[ "${1:-}" = "--full" ] && FULL=1

echo "==> 2/4 nqc (RCX / Scout)"
if [ -z "$FULL" ] && [ -x "$PREFIX/bin/nqc" ]; then
  echo "    already built, skipping (pass --full to rebuild)"
else
[ -d "$WORK/nqc" ] || git clone --depth 1 https://github.com/jverne/nqc.git "$WORK/nqc"
( cd "$WORK/nqc"
  # nqc waits ~0.5 s for a reply the RCX never sends to remote/message commands.
  # Re-enable the "no reply expected" case (commented out upstream) so the Remote is fast.
  perl -0pi -e 's|/\*\n(\s*case kRCX_Message:)|$1|; s|(return 0;\s*// unconfirmed\n)\*/\n|$1|' rcxlib/RCX_Link.cpp
  make clean >/dev/null 2>&1 || true
  make bin; make bin/mkdata; make nqh; make nub        # generate files in order
  make compiler/parse.cpp; make compiler/lexer.cpp
  make -j"$(sysctl -n hw.ncpu)"
  cp bin/nqc "$PREFIX/bin/nqc"
  cp firmware/*.lgo "$PREFIX/share/firmware/" )
fi
cp "$FW"/*.lgo "$PREFIX/share/firmware/"      # bundled copies (offline)

echo "==> 3/4 nbc (NXT compiler, compile-only: the app uploads over USB itself)"
if [ -z "$FULL" ] && [ -x "$PREFIX/bin/nbc" ]; then
  echo "    already built, skipping (pass --full to rebuild)"
else
[ -d "$WORK/nbc-compiler" ] || git clone --depth 1 https://github.com/pierre-24/nbc-compiler.git "$WORK/nbc-compiler"
( cd "$WORK/nbc-compiler/src/NXT"
  make clean >/dev/null 2>&1 || true
  make all PFLAGS="-S2cdghi -dRELEASE -vewnhi -l -Fu../commons -Fu. -Fu../bricktools"
  cp nbc "$PREFIX/bin/nbc"
  cp NBCCommon.h NXCDefs.h NXTDefs.h "$PREFIX/share/brickcode/nbc/" )
fi

echo "==> 4/4 BrickCode Studio"
# -DBLOCKS_DIR tells the binary where the visual block editor landed.
BLOCKS="$PREFIX/share/brickcode-studio/blocks"
mkdir -p "$BLOCKS"
cp "$(cd "$(dirname "$0")/.." && pwd)/blocks/brickcode-blocks.html" "$BLOCKS/"
cp "$(cd "$(dirname "$0")/.." && pwd)/blocks/brickcode-blocks-rcx.html" "$BLOCKS/"
cp "$(cd "$(dirname "$0")/.." && pwd)/blocks/brickcode-blocks-nxt.html" "$BLOCKS/"
cp "$(cd "$(dirname "$0")/.." && pwd)/blocks/brickcode-blocks-spy.html" "$BLOCKS/"
cp "$(cd "$(dirname "$0")/.." && pwd)/pybricks/pybricks-blocks.html" "$BLOCKS/"
cp "$(cd "$(dirname "$0")/.." && pwd)/pybricks/inventor-blocks.html" "$BLOCKS/"
cp "$(cd "$(dirname "$0")/.." && pwd)/pybricks/spike-blocks.html" "$BLOCKS/"
cp "$(cd "$(dirname "$0")/.." && pwd)/pybricks/technic-blocks.html" "$BLOCKS/"
cp "$(cd "$(dirname "$0")/.." && pwd)/pybricks/boost-blocks.html" "$BLOCKS/"
cp "$(cd "$(dirname "$0")/.." && pwd)/pybricks/essential-blocks.html" "$BLOCKS/"
cp "$(cd "$(dirname "$0")/.." && pwd)/pybricks/city-blocks.html" "$BLOCKS/"
cp "$(cd "$(dirname "$0")/.." && pwd)/wedo/wedo-blocks.html" "$BLOCKS/"
cp "$(cd "$(dirname "$0")/.." && pwd)/movehub/movehub-blocks.html" "$BLOCKS/"
cp "$(cd "$(dirname "$0")/.." && pwd)/duplo/duplo-control.html" "$BLOCKS/"
FONTS="$PREFIX/share/brickcode-studio/fonts"
mkdir -p "$FONTS"
cp "$SRC/Orbitron-ExtraBold.ttf" "$SRC/Orbitron-OFL.txt" "$FONTS/"
cc -O2 -DBLOCKS_DIR="\"$BLOCKS\"" \
   $(pkg-config --cflags gtk4 libusb-1.0 fontconfig) -o "$PREFIX/bin/brickcode-studio" \
   "$SRC/brickcode-studio.c" "$SRC/macfont.c" $(pkg-config --libs gtk4 libusb-1.0 fontconfig) \
   -framework CoreText -framework CoreFoundation

# A small .app so it can be started from Finder / Spotlight
APP="$HOME/Applications/BrickCode Studio.app"
mkdir -p "$APP/Contents/MacOS"
cat > "$APP/Contents/MacOS/BrickCodeStudio" <<LAUNCH
#!/bin/bash
export PATH="/opt/homebrew/bin:/usr/local/bin:\$PATH"
exec "$PREFIX/bin/brickcode-studio" "\$@"
LAUNCH
chmod +x "$APP/Contents/MacOS/BrickCodeStudio"
# App icon (.icns built from the PNG)
mkdir -p "$APP/Contents/Resources" /tmp/cbs.iconset
for s in 16 32 64 128 256 512; do
  sips -z $s $s "$SRC/brickcode-studio.png" --out /tmp/cbs.iconset/icon_${s}x${s}.png >/dev/null
done
iconutil -c icns /tmp/cbs.iconset -o "$APP/Contents/Resources/AppIcon.icns" || true
rm -rf /tmp/cbs.iconset
# Read from the source rather than written here again: this said 2.2.0 for
# three releases, because nothing made it follow.
VER=$(sed -n 's/.*APP_VERSION *"\([^"]*\)".*/\1/p' "$SRC/brickcode-studio.c" | head -1)
[ -n "$VER" ] || { echo "Cannot read APP_VERSION from brickcode-studio.c"; exit 1; }
cat > "$APP/Contents/Info.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleName</key><string>BrickCode Studio</string>
  <key>CFBundleIconFile</key><string>AppIcon</string>
  <key>CFBundleExecutable</key><string>BrickCodeStudio</string>
  <key>CFBundleIdentifier</key><string>org.brickcode.Studio</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleShortVersionString</key><string>$VER</string>
  <key>CFBundleVersion</key><string>$VER</string>
  <key>NSHighResolutionCapable</key><true/>
</dict></plist>
PLIST

echo
echo "Done. Start it from: $APP"
echo "or in a terminal:    $PREFIX/bin/brickcode-studio"
echo "RCX firmware files:  $PREFIX/share/firmware  (e.g. firm0328.lgo)"
echo "Block editor:        $BLOCKS/brickcode-blocks.html"
echo "Pybricks editor:     $BLOCKS/pybricks-blocks.html"
echo "Robot Inventor:      $BLOCKS/inventor-blocks.html"
echo "SPIKE Prime:         $BLOCKS/spike-blocks.html"
echo "Technic Hub:         $BLOCKS/technic-blocks.html"
echo "BOOST Move Hub:      $BLOCKS/boost-blocks.html"
echo "SPIKE Essential:     $BLOCKS/essential-blocks.html"
echo "City Hub:            $BLOCKS/city-blocks.html"
echo "WeDo 2.0:            $BLOCKS/wedo-blocks.html"
echo "Move Hub (beta):     $BLOCKS/movehub-blocks.html"
echo "DUPLO train (beta):  $BLOCKS/duplo-control.html"
echo "Spybot:              $BLOCKS/brickcode-blocks-spy.html"
