/* Files on the NXT, against a pretend NXT that follows the LEGO protocol as
 * nxt-python drives it: one handle per search, closed at the end.
 *
 *     cc -Wall -o /tmp/nxtfile_test nxtfile_test.c && /tmp/nxtfile_test
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../nxtfile.inc"

static int fails = 0;
static void check(const char *what, int ok) {
    printf("%s %s\n", ok ? "ok  " : "FAIL", what);
    if (!ok) fails++;
}

static struct { const char *name; int size; } DISK[] = {
    { "datalog.csv", 612 }, { "Line.rxe", 3204 }, { "temp.csv", 58 }, { "empty.csv", 0 },
};
#define NFILES 4

static struct { int open, pos, file, search; char ext[8]; } nxt[16];
static int open_handles, biggest_read, silent_after = -1, busy_name_seen;

static uint8_t byte_of(int file, int pos) { return (uint8_t)(file * 37 + pos); }

static int matches(const char *pattern, const char *name) {
    const char *dot = strrchr(name, '.');
    return strcmp(pattern, "*.*") == 0 || (dot && strcmp(pattern + 1, dot) == 0);
}

static int next_match(const char *pattern, int from) {
    for (int i = from; i < NFILES; i++)
        if (matches(pattern, DISK[i].name)) return i;
    return -1;
}

static void put_entry(uint8_t *r, int file) {
    strcpy((char *)r + 4, DISK[file].name);
    for (int i = 0; i < 4; i++) r[24 + i] = (uint8_t)(DISK[file].size >> (8 * i));
}

static int fake(void *ctx, const uint8_t *q, int n, uint8_t *r, int size) {
    (void)ctx; (void)size;
    if (silent_after == 0) return 0;
    if (silent_after > 0) silent_after--;
    memset(r, 0, 64);
    r[0] = 0x02; r[1] = q[1];
    int h = q[2];
    switch (q[1]) {
    case 0x86: {                                        /* find first */
        const char *pattern = (const char *)q + 2;
        int f = next_match(pattern, 0);
        if (f < 0) { r[2] = 0x87; return 4; }
        for (h = 1; h < 16 && nxt[h].open; h++) ;
        nxt[h].open = nxt[h].search = 1; nxt[h].pos = f + 1;
        snprintf(nxt[h].ext, sizeof nxt[h].ext, "%s", pattern);
        open_handles++; r[3] = (uint8_t)h; put_entry(r, f);
        return 28;
    }
    case 0x87: {                                        /* find next */
        if (!nxt[h].open || !nxt[h].search) { r[2] = 0x93; return 4; }
        int f = next_match(nxt[h].ext, nxt[h].pos);
        r[3] = (uint8_t)h;
        if (f < 0) { r[2] = 0x87; return 4; }
        nxt[h].pos = f + 1; put_entry(r, f);
        return 28;
    }
    case 0x80: {                                        /* open read */
        int f;
        for (f = 0; f < NFILES && strcmp(DISK[f].name, (const char *)q + 2); f++) ;
        if (f == NFILES) { r[2] = 0x87; return 8; }
        for (h = 1; h < 16 && nxt[h].open; h++) ;
        nxt[h].open = 1; nxt[h].search = 0; nxt[h].pos = 0; nxt[h].file = f;
        open_handles++; r[3] = (uint8_t)h;
        for (int i = 0; i < 4; i++) r[4 + i] = (uint8_t)(DISK[f].size >> (8 * i));
        return 8;
    }
    case 0x82: {                                        /* read */
        int want = q[3] | (q[4] << 8);
        if (want > biggest_read) biggest_read = want;
        if (!nxt[h].open || nxt[h].search) { r[2] = 0x93; return 6; }
        if (nxt[h].pos + want > DISK[nxt[h].file].size) { r[2] = 0x85; return 6; }
        r[3] = (uint8_t)h; r[4] = (uint8_t)want; r[5] = (uint8_t)(want >> 8);
        for (int i = 0; i < want; i++) r[6 + i] = byte_of(nxt[h].file, nxt[h].pos + i);
        nxt[h].pos += want;
        return 6 + want;
    }
    case 0x84:                                          /* close */
        if (nxt[h].open) { nxt[h].open = 0; open_handles--; }
        r[3] = (uint8_t)h;
        return 4;
    }
    (void)n; (void)busy_name_seen;
    r[2] = 0xBE;
    return 3;
}

int main(void) {
    NxtFile f[NXTF_MAX];
    int n = nxtf_list(fake, NULL, "*.*", f, NXTF_MAX);
    check("lists every file", n == 4);
    check("names and sizes", n == 4 && !strcmp(f[0].name, "datalog.csv") && f[0].size == 612 &&
                             !strcmp(f[1].name, "Line.rxe") && f[1].size == 3204);
    check("search handle closed", open_handles == 0);
    check("pattern filters", nxtf_list(fake, NULL, "*.csv", f, NXTF_MAX) == 3);
    check("no match is an empty list", nxtf_list(fake, NULL, "*.zzz", f, NXTF_MAX) == 0);

    uint8_t *data = NULL;
    size_t size = 0;
    int status = nxtf_read(fake, NULL, "datalog.csv", &data, &size);
    int same = status == 0 && size == 612;
    for (size_t i = 0; same && i < size; i++) same = data[i] == byte_of(0, (int)i);
    check("reads the whole file", same);
    check("fits one USB packet", biggest_read == 58);
    check("file handle closed", open_handles == 0);
    free(data); data = NULL;

    check("exactly one packet", nxtf_read(fake, NULL, "temp.csv", &data, &size) == 0 && size == 58);
    free(data); data = NULL;
    check("empty file", nxtf_read(fake, NULL, "empty.csv", &data, &size) == 0 && size == 0);
    free(data); data = NULL;
    check("missing file gives the NXT's code",
          nxtf_read(fake, NULL, "nope.csv", &data, &size) == 0x87 && !data);

    silent_after = 3;                                   /* the cable comes out */
    check("lost connection", nxtf_read(fake, NULL, "Line.rxe", &data, &size) == -1 && !data);
    silent_after = 0;
    check("no answer to a list", nxtf_list(fake, NULL, "*.*", f, NXTF_MAX) == -1);
    silent_after = -1;

    char safe[32];
    nxtf_safe_name(safe, sizeof safe, "../a\\b:c.csv");
    check("no folders in a name", !strcmp(safe, ".._a_b_c.csv"));
    nxtf_safe_name(safe, sizeof safe, "..");
    check("no parent folder", !strcmp(safe, "file"));

    char path[512];
    remove("/tmp/nxtf_x.csv"); remove("/tmp/nxtf_x (2).csv");
    nxtf_free_path(path, sizeof path, "/tmp", "nxtf_x.csv");
    check("free name is used as is", !strcmp(path, "/tmp/nxtf_x.csv"));
    FILE *fp = fopen(path, "wb"); if (fp) fclose(fp);
    nxtf_free_path(path, sizeof path, "/tmp", "nxtf_x.csv");
    check("an existing file is never overwritten", !strcmp(path, "/tmp/nxtf_x (2).csv"));
    remove("/tmp/nxtf_x.csv");

    printf("FAILS: %d\n", fails);
    return fails != 0;
}
