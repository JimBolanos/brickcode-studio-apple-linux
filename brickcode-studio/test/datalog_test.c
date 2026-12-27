/* The datalog export's pure pieces: reading one line of
 * `nqc -datalog_full`, and writing it as a CSV row.
 *
 *     cc -Wall -o /tmp/datalog_test datalog_test.c && /tmp/datalog_test
 */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include "../datalog.inc"

static int fails = 0;

/* want == NULL: the line is not a datalog entry */
static void line(const char *in, const char *want) {
    DlogRow row;
    char got[64] = "";
    int ok = dlog_parse_line(in, &row);
    if (ok) dlog_csv_row(got, sizeof got, 1, &row);
    if (want ? (ok && strcmp(got, want) == 0) : !ok) printf("ok   \"%s\"\n", in);
    else { printf("FAIL \"%s\": got %s\n", in, ok ? got : "(nothing)"); fails++; }
}

/* The text export is the line itself, as BricxCC saves it */
static void text(const char *in) {
    DlogRow row;
    char got[64] = "", want[64];
    snprintf(want, sizeof want, "%s\n", in);
    if (dlog_parse_line(in, &row)) dlog_text_row(got, sizeof got, &row);
    if (strcmp(got, want) == 0) printf("ok   text \"%s\"\n", in);
    else { printf("FAIL text \"%s\": got %s\n", in, got); fails++; }
}

int main(void) {
    text("Sensor 1: 45");
    text("Variable 3: 10");
    text("Timer 0: 128");
    text("Sensor 2: -20");
    text("Watch: 754");
    text("60: 5");
    line("Sensor 1: 45",    "1,Sensor,1,45\n");
    line("Variable 3: 10",  "1,Variable,3,10\n");
    line("Timer 0: 128",    "1,Timer,0,128\n");
    line("Sensor 2: -20",   "1,Sensor,2,-20\n");
    line("Watch: 754",      "1,Watch,,754\n");
    line("60: 5",           "1,0x60,,5\n");       /* a source nqc cannot name */
    line("Sensor 3: 7\r",   "1,Sensor,3,7\n");

    line("", NULL);
    line("Fetching Datalog......", NULL);
    line("$ nqc -TRCX2 -datalog_full", NULL);
    line("Sensor 1: ", NULL);
    line("Sensor 1: 45 extra", NULL);
    line("Error: 5", NULL);
    line("\xE2\x9C\x94 Finished.", NULL);

    printf("FAILS: %d\n", fails);
    return fails != 0;
}
