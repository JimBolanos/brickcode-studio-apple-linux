/* Editor tabs: + and Open add tabs, × asks before discarding, closing the window
 * asks for every unsaved tab, and tabs with files come back on the next start.
 * Needs a display:  xvfb-run ./tabs_test
 * cc test/tabs_test.c $(pkg-config --cflags --libs gtk4 libusb-1.0 fontconfig) -lm -o tabs_test
 */
#define main app_main
#include "../brickcode-studio.c"
#undef main

#define ON_DISK "task main() { /* on disk */ }\n"
#define TYPED   "task main() { /* typed, not saved */ }\n"
#define OTHER   "task main() { /* other */ }\n"

static int fails, finished;
#define CHECK(c) do { if (!(c)) { fails++; printf("FAIL line %d: %s\n", __LINE__, #c); } } while (0)

static char *program, *other, *gone, *latin1;
static GtkWidget *win;
static AppState *st;

static GtkWidget *find(GtkWidget *w, const char *name) {
    if (strcmp(gtk_widget_get_name(w), name) == 0) return w;
    for (GtkWidget *c = gtk_widget_get_first_child(w); c; c = gtk_widget_get_next_sibling(c)) {
        GtkWidget *r = find(c, name);
        if (r) return r;
    }
    return NULL;
}

static GtkWidget *button(GtkWidget *w, const char *text) {
    if (GTK_IS_BUTTON(w) && g_strcmp0(gtk_button_get_label(GTK_BUTTON(w)), text) == 0) return w;
    for (GtkWidget *c = gtk_widget_get_first_child(w); c; c = gtk_widget_get_next_sibling(c)) {
        GtkWidget *r = button(c, text);
        if (r) return r;
    }
    return NULL;
}

static void settle(void) {
    gint64 end = g_get_monotonic_time() + 300 * 1000;
    while (g_get_monotonic_time() < end) g_main_context_iteration(NULL, FALSE);
}

static void click(GtkWidget *b) {
    CHECK(b != NULL);
    if (b) g_signal_emit_by_name(b, "clicked");
    settle();
}

#define CLICK(name) click(find(win, name))

/* The answer button of the "Save changes?" question, or NULL if there is none. */
static GtkWidget *answer(const char *text) {
    GListModel *tops = gtk_window_get_toplevels();
    for (guint i = 0; i < g_list_model_get_n_items(tops); i++) {
        GtkWidget *t = g_list_model_get_item(tops, i);
        g_object_unref(t);
        if (t != win && gtk_widget_get_mapped(t) && button(t, text)) return button(t, text);
    }
    return NULL;
}

static gboolean editor_is(const char *text) {
    GtkTextBuffer *b = gtk_text_view_get_buffer(st->editor);
    GtkTextIter s, e;
    gtk_text_buffer_get_bounds(b, &s, &e);
    char *now = gtk_text_buffer_get_text(b, &s, &e, FALSE);
    gboolean same = strcmp(now, text) == 0;
    g_free(now);
    return same;
}

static void type(const char *text) {
    gtk_text_buffer_set_text(gtk_text_view_get_buffer(st->editor), text, -1);
    settle();
}

static gboolean file_is(const char *path) { return g_strcmp0(st->current_file, path) == 0; }

static void close_window(void) {
    gtk_window_close(GTK_WINDOW(win));
    settle();
}

static void first_run(void) {
    CHECK(st->tabs->len == 1 && !st->current_file && !st->dirty);

    /* + adds a tab and asks nothing; each tab keeps its own text */
    type(TYPED);
    CLICK("new-program");
    CHECK(st->tabs->len == 2);
    CHECK(answer("Cancel") == NULL);
    CHECK(editor_is(mode_template(MODE_NQC)));
    CLICK("tab-0");
    CHECK(editor_is(TYPED));
    CHECK(st->dirty);

    /* each tab keeps its language */
    CLICK("tab-1");
    set_mode(st, MODE_NXC);
    settle();
    CLICK("tab-0");
    CHECK(st->mode == MODE_NQC && editor_is(TYPED));
    CLICK("tab-1");
    CHECK(st->mode == MODE_NXC && editor_is(mode_template(MODE_NXC)));

    /* Open reuses an untouched tab, and cannot be undone into the starter */
    CHECK(open_path(st, program));
    settle();
    CHECK(st->tabs->len == 2 && file_is(program) && editor_is(ON_DISK));
    CHECK(st->mode == MODE_NQC && !st->dirty);
    CHECK(!gtk_text_buffer_get_can_undo(st->buffer));

    /* a file already open is shown, not opened twice */
    CLICK("tab-0");
    CHECK(open_path(st, program));
    CHECK(st->tabs->len == 2 && st->tab == 1);

    /* otherwise Open adds a tab */
    CHECK(open_path(st, other));
    CHECK(st->tabs->len == 3 && st->mode == MODE_NXC && editor_is(OTHER));

    /* × on a saved tab: no question, and the view stays where it was */
    CLICK("tab-1");
    CLICK("close-tab-2");
    CHECK(st->tabs->len == 2 && st->tab == 1 && file_is(program));
    CHECK(answer("Cancel") == NULL);

    /* × on an unsaved tab asks */
    CLICK("close-tab-0");
    CHECK(answer("Don't save") != NULL);
    click(answer("Cancel"));
    CHECK(st->tabs->len == 2 && st->tab == 0 && editor_is(TYPED));
    CLICK("close-tab-0");
    click(answer("Don't save"));
    CHECK(st->tabs->len == 1 && file_is(program) && editor_is(ON_DISK));

    /* Save writes the file; closing the last tab leaves a new one */
    type(TYPED);
    CLICK("close-tab-0");
    click(answer("Save"));
    char *saved = NULL;
    g_file_get_contents(program, &saved, NULL, NULL);
    CHECK(g_strcmp0(saved, TYPED) == 0);
    g_free(saved);
    CHECK(st->tabs->len == 1 && !st->current_file && !st->dirty);

    /* a file that is not UTF-8 is not opened, so Save cannot damage it */
    CHECK(!open_path(st, latin1));
    CHECK(st->tabs->len == 1 && !st->current_file);

    /* the NXT is never handed a .nqc, nor the RCX a .nxc */
    CHECK(open_path(st, program));
    set_mode(st, MODE_NXC);
    settle();
    CHECK(st->mode == MODE_NXC && !st->current_file && st->tabs->len == 2);
    CLICK("tab-0");
    CHECK(st->mode == MODE_NQC && file_is(program) && editor_is(TYPED));
    set_mode(st, MODE_NXC);
    settle();
    CHECK(st->mode == MODE_NXC && !st->current_file && st->tabs->len == 2 && st->tab == 1);
    set_mode(st, MODE_NQC);
    settle();
    CHECK(st->mode == MODE_NQC && !st->current_file && st->tabs->len == 2 && st->tab == 1);
    CHECK(open_path(st, other));
    set_mode(st, MODE_NQC);
    settle();
    CHECK(st->mode == MODE_NQC && !file_is(other));
    while (st->tabs->len > 1) CLICK("close-tab-0");
    CLICK("close-tab-0");
    set_mode(st, MODE_NQC);
    settle();
    CHECK(st->tabs->len == 1 && !st->current_file && !st->dirty);

    /* closing the window asks for every unsaved tab */
    type(TYPED);
    CLICK("new-program");
    type(OTHER);
    close_window();
    CHECK(answer("Don't save") != NULL);
    click(answer("Don't save"));
    CHECK(answer("Don't save") != NULL);   /* the second tab */
    click(answer("Cancel"));
    CHECK(gtk_widget_get_mapped(win));
    CHECK(st->dirty);
    CLICK("close-tab-0");                  /* the first one still asks */
    CHECK(answer("Don't save") != NULL);
    click(answer("Don't save"));
    CLICK("close-tab-0");
    click(answer("Don't save"));
    CHECK(st->tabs->len == 1 && !st->dirty);

    /* what comes back next time: two files, the first one in front */
    CHECK(open_path(st, program));
    CHECK(open_path(st, gone));
    CHECK(open_path(st, other));
    CLICK("new-program");
    CLICK("tab-0");
    g_remove(gone);
    finished = 1;
    close_window();
}

static void restore_run(void) {
    CHECK(st->tabs->len == 2);
    CHECK(st->tab == 0 && file_is(program) && editor_is(TYPED) && !st->dirty);
    CLICK("tab-1");
    CHECK(file_is(other) && st->mode == MODE_NXC && editor_is(OTHER));
    finished = 1;
    close_window();
}

static gboolean run_checks(gpointer app) {
    win = GTK_WIDGET(gtk_application_get_active_window(GTK_APPLICATION(app)));
    st = g_object_get_data(G_OBJECT(win), "st");
    CHECK(st != NULL);
    if (st) ((void (*)(void))g_object_get_data(G_OBJECT(app), "checks"))();
    if (!finished) g_application_quit(G_APPLICATION(app));
    return G_SOURCE_REMOVE;
}

static void on_activate(GtkApplication *app, gpointer data) {
    activate(app, data);
    g_timeout_add(800, run_checks, app);
}

int main(int argc, char **argv) {
    gboolean restore = argc > 1;
    char *cfg = restore ? argv[1]                             /* never the real settings */
                        : g_dir_make_tmp("bc-tabs-XXXXXX", NULL);
    g_setenv("XDG_CONFIG_HOME", cfg, TRUE);
    g_setenv("LANG", "en_US.UTF-8", TRUE);
    program = g_build_filename(cfg, "robot.nqc", NULL);
    other = g_build_filename(cfg, "other.nxc", NULL);
    gone = g_build_filename(cfg, "gone.nqc", NULL);
    latin1 = g_build_filename(cfg, "latin1.nqc", NULL);
    if (!restore) {
        g_file_set_contents(program, ON_DISK, -1, NULL);
        g_file_set_contents(other, OTHER, -1, NULL);
        g_file_set_contents(gone, ON_DISK, -1, NULL);
        g_file_set_contents(latin1, "// se\xf1or\n", -1, NULL);
    }
    load_app_font();
    GtkApplication *app = gtk_application_new("org.brickcode.TabsTest", G_APPLICATION_NON_UNIQUE);
    g_object_set_data(G_OBJECT(app), "checks",
                      restore ? (gpointer)restore_run : (gpointer)first_run);
    g_signal_connect(app, "activate", G_CALLBACK(on_activate), NULL);
    g_application_run(G_APPLICATION(app), 0, NULL);
    g_object_unref(app);
    CHECK(finished);

    if (!restore) {
        char *again[] = { argv[0], cfg, NULL };
        int status = 1;
        fflush(stdout);
        g_spawn_sync(NULL, again, NULL, G_SPAWN_CHILD_INHERITS_STDIN, NULL, NULL,
                     NULL, NULL, &status, NULL);
        CHECK(status == 0);
        printf("FAILS %d\n", fails);
    }
    return fails != 0;
}
