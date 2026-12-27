/* Files on the NXT, over the LEGO protocol: list them and read one back.
 * No GTK and no libusb here, so test/nxtfile_test.c can include it on its own. */

#define NXTF_MAX    256   /* files in one list */
#define NXTF_CHUNK  58    /* data per read: a 64-byte USB packet less its 6-byte header */
#define NXTF_NOT_FOUND 0x87

/* Sends `req`, fills `reply` (64 bytes); returns the reply length, 0 on failure. */
typedef int (*NxtTransact)(void *ctx, const uint8_t *req, int req_len,
                           uint8_t *reply, int reply_size);

typedef struct { char name[21]; uint32_t size; } NxtFile;

static uint32_t nxtf_u32(const uint8_t *p) {
    return p[0] | (p[1] << 8) | (p[2] << 16) | ((uint32_t)p[3] << 24);
}

static void nxtf_close(NxtTransact t, void *ctx, uint8_t handle) {
    uint8_t req[3] = { 0x01, 0x84, handle }, reply[64];
    t(ctx, req, sizeof req, reply, sizeof reply);
}

/* A request that carries a file name. */
static int nxtf_named(NxtTransact t, void *ctx, uint8_t op, const char *name, uint8_t *reply) {
    uint8_t req[22] = { 0x01, op };
    strncpy((char *)req + 2, name, 19);
    return t(ctx, req, sizeof req, reply, 64);
}

/* The files that match `pattern` ("*.*", "*.csv"). Returns how many, or -1
 * when the NXT did not answer. The search keeps one handle until the end. */
static int nxtf_list(NxtTransact t, void *ctx, const char *pattern, NxtFile *out, int max) {
    uint8_t reply[64];
    if (nxtf_named(t, ctx, 0x86, pattern, reply) < 4) return -1;
    if (reply[2] == NXTF_NOT_FOUND) return 0;
    if (reply[2] != 0) return -1;

    uint8_t handle = reply[3];
    uint8_t next[3] = { 0x01, 0x87, handle };
    int n = 0, len = 28;
    while (len >= 28 && reply[2] == 0 && n < max) {
        memcpy(out[n].name, reply + 4, 20);
        out[n].name[20] = 0;
        out[n].size = nxtf_u32(reply + 24);
        n++;
        len = t(ctx, next, sizeof next, reply, sizeof reply);
        if (len < 3) n = -1;
        if (n < 0) break;
    }
    nxtf_close(t, ctx, handle);
    return n;
}

/* Reads a whole file into *data (the caller frees it). Returns 0, the NXT's
 * error code, or -1 when it stopped answering. */
static int nxtf_read(NxtTransact t, void *ctx, const char *name,
                     uint8_t **data, size_t *size) {
    uint8_t reply[64];
    *data = NULL;
    *size = 0;
    if (nxtf_named(t, ctx, 0x80, name, reply) < 3) return -1;
    if (reply[2] != 0) return reply[2];

    uint8_t handle = reply[3];
    size_t total = nxtf_u32(reply + 4), done = 0;
    int status = total > (1 << 20) ? -1 : 0;   /* the NXT's flash is far smaller */
    uint8_t *buf = status ? NULL : malloc(total + 1);
    if (!buf) status = -1;

    while (!status && done < total) {
        size_t want = total - done < NXTF_CHUNK ? total - done : NXTF_CHUNK;
        uint8_t req[5] = { 0x01, 0x82, handle, (uint8_t)want, 0 };
        int len = t(ctx, req, sizeof req, reply, sizeof reply);
        if (len < 3) status = -1;
        else if (reply[2] != 0) status = reply[2];
        else if (len < 6 + (int)want || (size_t)(reply[4] | (reply[5] << 8)) != want) status = -1;
        else { memcpy(buf + done, reply + 6, want); done += want; }
    }
    nxtf_close(t, ctx, handle);
    if (status) { free(buf); return status; }
    *data = buf;
    *size = total;
    return 0;
}

/* A name from the brick, made safe to use as a file name here. */
static void nxtf_safe_name(char *out, size_t size, const char *name) {
    snprintf(out, size, "%s", strcmp(name, ".") && strcmp(name, "..") && *name ? name : "file");
    for (char *p = out; *p; p++)
        if (*p == '/' || *p == '\\' || *p == ':') *p = '_';
}

/* dir/name, or dir/name (2).ext and so on when that file already exists. */
static void nxtf_free_path(char *out, size_t size, const char *dir, const char *name) {
    char safe[32];
    nxtf_safe_name(safe, sizeof safe, name);
    const char *dot = strrchr(safe, '.');
    int stem = dot && dot != safe ? (int)(dot - safe) : (int)strlen(safe);
    snprintf(out, size, "%s/%s", dir, safe);
    for (int i = 2; i < 1000; i++) {
        FILE *f = fopen(out, "rb");
        if (!f) return;
        fclose(f);
        snprintf(out, size, "%s/%.*s (%d)%s", dir, stem, safe, i, safe + stem);
    }
}
