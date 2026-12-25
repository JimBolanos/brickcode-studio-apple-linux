/* ------------------------------------------------------------------------
 * Is there a newer release? The two pure pieces of the answer, kept apart so
 * test/update_test.c can check them without the app.
 * --------------------------------------------------------------------- */

typedef enum { UPD_IDLE, UPD_CHECKING, UPD_CURRENT, UPD_NEWER, UPD_FAILED } UpdState;

/* The "tag_name" of GitHub's latest-release JSON, without its leading v.
 * Only digits and dots come out: the result is shown to the user, so nothing
 * else in the answer gets a way onto the screen. Returns 0 if there is none. */
static int upd_parse_tag(const char *json, char *out, size_t n) {
    const char *p = json ? strstr(json, "\"tag_name\"") : NULL;
    size_t len = 0;
    if (!p) return 0;
    p += strlen("\"tag_name\"");
    while (isspace((unsigned char) *p)) p++;
    if (*p++ != ':') return 0;
    while (isspace((unsigned char) *p)) p++;
    if (*p++ != '"') return 0;
    if (*p == 'v' || *p == 'V') p++;
    if (!isdigit((unsigned char) *p)) return 0;
    while (isdigit((unsigned char) *p) || *p == '.') {
        if (len + 1 >= n) return 0;
        out[len++] = *p++;
    }
    out[len] = '\0';
    return *p == '"';
}

/* Number by number, so 2.10 is after 2.9; a missing number counts as 0. */
static int upd_is_newer(const char *found, const char *mine) {
    for (int i = 0; i < 4; i++) {
        char *fe, *me;
        long f = strtol(found, &fe, 10), m = strtol(mine, &me, 10);
        if (f != m) return f > m;
        found = *fe == '.' ? fe + 1 : fe;
        mine  = *me == '.' ? me + 1 : me;
    }
    return 0;
}

/* What an answer means. No answer (found == NULL) is only worth saying when
 * somebody pressed the button: being offline at startup is not news. */
static UpdState upd_judge(const char *found, const char *mine, int manual) {
    if (!found) return manual ? UPD_FAILED : UPD_IDLE;
    return upd_is_newer(found, mine) ? UPD_NEWER : UPD_CURRENT;
}
