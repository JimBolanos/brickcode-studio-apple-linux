/* The version check's two pure pieces: reading the tag out of GitHub's
 * "latest release" answer, and deciding whether it is newer than this build.
 *
 *     cc -Wall -o /tmp/update_test update_test.c && /tmp/update_test
 */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <ctype.h>
#include "../update.inc"

static int fails = 0;

static void tag(const char *what, const char *json, const char *want) {
    char got[32];
    int ok = upd_parse_tag(json, got, sizeof got);
    if (want ? (ok && strcmp(got, want) == 0) : !ok) printf("ok   %s\n", what);
    else { printf("FAIL %s: got %s\n", what, ok ? got : "(nothing)"); fails++; }
}

static void newer(const char *found, const char *mine, int want) {
    int got = upd_is_newer(found, mine);
    if (got == want) printf("ok   %s vs %s\n", found, mine);
    else { printf("FAIL %s vs %s: %d\n", found, mine, got); fails++; }
}

static void judge(const char *what, const char *found, int manual, UpdState want) {
    UpdState got = upd_judge(found, "2.6.0", manual);
    if (got == want) printf("ok   %s\n", what);
    else { printf("FAIL %s: state %d\n", what, got); fails++; }
}

int main(void) {
    tag("the tag of a release", "{\"url\":\"x\",\"tag_name\": \"v2.7.0\",\"name\":\"n\"}", "2.7.0");
    tag("without the v", "{\"tag_name\":\"2.7\"}", "2.7");
    tag("notes that mention tag_name", "{\"body\":\"see \\\"tag_name\\\": 9\",\"tag_name\":\"v3.0.0\"}", "3.0.0");
    tag("no release yet", "{\"message\":\"Not Found\"}", NULL);
    tag("not a version", "{\"tag_name\":\"nightly\"}", NULL);
    tag("markup in the tag", "{\"tag_name\":\"v2.7<b>\"}", NULL);
    tag("cut off", "{\"tag_name\":\"v2.7", NULL);
    tag("empty", "", NULL);

    newer("2.7.0", "2.6.0", 1);
    newer("2.6.1", "2.6.0", 1);
    newer("3.0", "2.6.0", 1);
    newer("2.10.0", "2.9.0", 1);
    newer("2.6.0", "2.6.0", 0);
    newer("2.6", "2.6.0", 0);
    newer("2.5.0", "2.6.0", 0);

    judge("a newer release", "2.7.0", 0, UPD_NEWER);
    judge("the same release", "2.6.0", 1, UPD_CURRENT);
    judge("startup check with no answer stays quiet", NULL, 0, UPD_IDLE);
    judge("the button with no answer says so", NULL, 1, UPD_FAILED);

    printf("\nFAILS: %d\n", fails);
    return fails != 0;
}
