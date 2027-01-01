#!/bin/bash
# Shared by install-arch.sh, install-debian.sh and install-fedora.sh: every
# step after the packages. Those three differ only in their package manager,
# and keeping three copies of this is how the Arch one came to be built
# without fontconfig, failing to link long after nqc and nbc were compiled.
#
# Sourced, not run: it expects PREFIX, SRC, FW and WORK to be set already.
# Do not run it on its own.

[ -n "$PREFIX" ] && [ -n "$SRC" ] && [ -n "$FW" ] && [ -n "$WORK" ] || {
  echo "_build.sh is sourced by the install-*.sh scripts, not run directly."
  exit 1
}

echo "==> 2/5 nqc (RCX / Scout)"
[ -d "$WORK/nqc" ] || git clone --depth 1 https://github.com/jverne/nqc.git "$WORK/nqc"
( cd "$WORK/nqc"
  # nqc waits ~0.5 s for a reply the RCX never sends to remote/message commands.
  # Re-enable the "no reply expected" case (commented out upstream) so the Remote is fast.
  perl -0pi -e 's|/\*\n(\s*case kRCX_Message:)|$1|; s|(return 0;\s*// unconfirmed\n)\*/\n|$1|' rcxlib/RCX_Link.cpp
  # Enable the Linux USB tower driver (commented out upstream). The old LegoUSB header is
  # not available any more, so a tiny stand-in is used (the kernel dropped that ioctl).
  sed -i 's/^\t#USBOBJ = RCX_USBTowerPipe_linux/\tUSBOBJ = RCX_USBTowerPipe_linux/' Makefile
  # The tower file name is hard-coded to the old /dev/usb/lego0; current kernels use legousbtower0.
  sed -i 's|/dev/usb/lego0|/dev/usb/legousbtower0|' rcxlib/RCX_USBTowerPipe_linux.cpp
  # Its Read() sleeps half of the timeout before every read (0.5 s per message); the macOS pipe does not.
  sed -i 's|^\tusleep(timeout_ms \* 1000 / 2);|\t/* no sleep */|' rcxlib/RCX_USBTowerPipe_linux.cpp
  # The kernel driver ignores the old timeout ioctl and blocks 200 ms on every empty read.
  # Wait with poll() and the requested timeout instead (like the macOS pipe does).
  sed -i 's|^#include <sys/ioctl.h>|#include <sys/ioctl.h>\n#include <poll.h>|' rcxlib/RCX_USBTowerPipe_linux.cpp
  perl -0pi -e 's|\n\tSetTimeout\(timeout_ms\);\n|\n\t{ struct pollfd p; p.fd = fd; p.events = POLLIN; p.revents = 0;\n\t  if (poll(&p, 1, (int)timeout_ms) <= 0) return 0; }\n|' rcxlib/RCX_USBTowerPipe_linux.cpp
  mkdir -p "$WORK/shim/LegoUSB"
  cat > "$WORK/shim/LegoUSB/legousbtower.h" <<'EOF'
#ifndef LEGOUSBTOWER_SHIM_H
#define LEGOUSBTOWER_SHIM_H
#include <sys/ioctl.h>
#define LEGO_TOWER_SET_READ_TIMEOUT _IOW('u', 0xFE, unsigned int)
#endif
EOF
  export CPLUS_INCLUDE_PATH="$WORK/shim"
  make clean >/dev/null 2>&1 || true
  make bin; make bin/mkdata; make nqh; make nub        # generate files in order
  make compiler/parse.cpp; make compiler/lexer.cpp
  make -j"$(nproc)"
  cp bin/nqc "$PREFIX/bin/nqc"
  cp firmware/*.lgo "$PREFIX/share/firmware/" )
cp "$FW"/*.lgo "$PREFIX/share/firmware/"      # bundled copies (offline)

echo "==> 3/5 nbc (NXT compiler, compile-only: the app uploads over USB itself)"
[ -d "$WORK/nbc-compiler" ] || git clone --depth 1 https://github.com/pierre-24/nbc-compiler.git "$WORK/nbc-compiler"
( cd "$WORK/nbc-compiler/src/NXT"
  make clean >/dev/null 2>&1 || true
  make all PFLAGS="-S2cdghi -dRELEASE -vewnhi -l -Fu../commons -Fu. -Fu../bricktools"
  cp nbc "$PREFIX/bin/nbc"
  cp NBCCommon.h NXCDefs.h NXTDefs.h "$PREFIX/share/brickcode/nbc/" )

echo "==> 4/5 BrickCode Studio"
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
   "$SRC/brickcode-studio.c" $(pkg-config --libs gtk4 libusb-1.0 fontconfig) -lm
mkdir -p "$HOME/.local/share/applications" "$HOME/.local/share/icons/hicolor/256x256/apps"
cp "$SRC/icon-256.png" "$HOME/.local/share/icons/hicolor/256x256/apps/brickcode-studio.png"
sed "s|^Exec=.*|Exec=$PREFIX/bin/brickcode-studio|" "$SRC/brickcode-studio.desktop" \
   > "$HOME/.local/share/applications/brickcode-studio.desktop"
update-desktop-database "$HOME/.local/share/applications" >/dev/null 2>&1 || true

echo "==> 5/5 USB access for the NXT (sudo, optional)"
read -r -p "Install the udev rule so the NXT works without root? [Y/n] " a
if [ "${a:-Y}" != "n" ] && [ "${a:-Y}" != "N" ]; then
  sudo install -Dm644 "$SRC/../nbc-git/70-nxt.rules" /etc/udev/rules.d/70-nxt.rules
  sudo udevadm control --reload-rules && sudo udevadm trigger
fi

echo
echo "Done. Start it from the app menu (BrickCode Studio) or run:"
echo "  $PREFIX/bin/brickcode-studio"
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
echo "Unplug and plug the NXT again so the USB rule applies."
