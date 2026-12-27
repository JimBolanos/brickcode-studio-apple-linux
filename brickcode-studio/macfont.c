/* macOS draws text with CoreText, which does not see fonts added through
 * fontconfig. This registers one font file for this process only. */
#include <CoreText/CoreText.h>
#include <string.h>

void mac_add_font(const char *path) {
    CFURLRef url = CFURLCreateFromFileSystemRepresentation(NULL,
        (const UInt8 *) path, (CFIndex) strlen(path), false);
    if (!url) return;
    CTFontManagerRegisterFontsForURL(url, kCTFontManagerScopeProcess, NULL);
    CFRelease(url);
}
