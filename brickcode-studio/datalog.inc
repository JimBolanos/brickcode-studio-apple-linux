/* The RCX datalog, as a spreadsheet can take it. `nqc -datalog_full` prints
 * one line per entry ("Sensor 1: 45"); these read that line and write the
 * matching CSV row. No GTK and no glib here, so test/datalog_test.c can
 * include it on its own. */

#define DLOG_CSV_HEADER "entry,source,number,value\n"

typedef struct {
    char source[10];   /* Sensor, Variable, Timer, Watch, or 0xNN */
    int number;        /* -1: the source has none */
    int value;
} DlogRow;

/* TRUE when `line` is exactly one datalog entry. */
static int dlog_parse_line(const char *line, DlogRow *row) {
    static const char *const numbered[] = { "Sensor", "Variable", "Timer" };
    int end = -1;
    unsigned type;

    row->number = -1;
    for (int i = 0; i < 3; i++) {
        size_t len = strlen(numbered[i]);
        if (strncmp(line, numbered[i], len) == 0 && line[len] == ' ' &&
            sscanf(line + len, "%d: %d %n", &row->number, &row->value, &end) == 2 &&
            end >= 0 && !line[len + end]) {
            strcpy(row->source, numbered[i]);
            return 1;
        }
    }
    end = -1;
    if (sscanf(line, "Watch: %d %n", &row->value, &end) == 1 &&
        end >= 0 && !line[end]) {
        strcpy(row->source, "Watch");
        return 1;
    }
    end = -1;
    if (strlen(line) > 3 && line[2] == ':' &&
        sscanf(line, "%2x: %d %n", &type, &row->value, &end) == 2 &&
        end >= 0 && !line[end]) {
        snprintf(row->source, sizeof row->source, "0x%02x", type);
        return 1;
    }
    return 0;
}

/* `entry` counts from 1. Writes the row, newline included. */
static void dlog_csv_row(char *out, size_t size, int entry, const DlogRow *row) {
    char number[16] = "";
    if (row->number >= 0) snprintf(number, sizeof number, "%d", row->number);
    snprintf(out, size, "%d,%s,%s,%d\n", entry, row->source, number, row->value);
}

/* The line as `nqc -datalog_full` prints it and BricxCC saves it. */
static void dlog_text_row(char *out, size_t size, const DlogRow *row) {
    if (row->number >= 0)
        snprintf(out, size, "%s %d: %d\n", row->source, row->number, row->value);
    else    /* Watch, or a source without a name: "0x60" is written "60" */
        snprintf(out, size, "%s: %d\n",
                 row->source + (row->source[0] == '0' ? 2 : 0), row->value);
}
