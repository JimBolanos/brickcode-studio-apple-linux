/* New, Open and closing the window must not throw away unsaved changes.
 * Needs a display:  xvfb-run ./unsaved_test
 * cc test/unsaved_test.c $(pkg-config --cflags --libs gtk4 libusb-1.0 fontconfig) -lm -o unsaved_test
 */
#define main app_main
#include "../brickcode-studio.c"
#undef main

#define ON_DISK "task main() { /* on disk */ }\n"
#define TYPED   "task main() { /* typed, not saved */ }\n"

static int fails, finished;
#define CHECK(c) do { if (!(c)) { fails++; printf("FAIL line %d: %s\n", __LINE__, #c); } } while (0)

static char *program;
static GtkWidget *win;
static GtkTextBuffer *editor;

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

static char *text_of(GtkTextBuffer *b) {
    GtkTextIter s, e;
    gtk_text_buffer_get_bounds(b, &s, &e);
    return gtk_text_buffer_get_text(b, &s, &e, FALSE);
}

static gboolean editor_is(const char *text) {
    char *now = text_of(editor);
    gboolean same = strcmp(now, text) == 0;
    g_free(now);
    return same;
}

static void settle(void) {
    gint64 end = g_get_monotonic_time() + 500 * 1000;
    while (g_get_monotonic_time() < end) g_main_context_iteration(NULL, FALSE);
}

static void click(GtkWidget *b) {
    CHECK(b != NULL);
    if (b) g_signal_emit_by_name(b, "clicked");
    settle();
}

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

static void type_something(void) { gtk_text_buffer_set_text(editor, TYPED, -1); settle(); }

static gboolean run_checks(gpointer app) {
    win = GTK_WIDGET(gtk_application_get_active_window(GTK_APPLICATION(app)));
    /* Put robot.nqc in the editor, as if just opened. Opening the Remote
     * and pressing one of its buttons leaves the app's state in remote_st. */
    click(button(find(win, "tools-nqc"), "Remote"));
    GtkWidget *message = answer("1");
    click(message);
    AppState *st = remote_st;
    if (message) gtk_window_destroy(GTK_WINDOW(gtk_widget_get_root(message)));
    settle();
    CHECK(st != NULL);
    if (!st) { g_application_quit(G_APPLICATION(app)); return G_SOURCE_REMOVE; }
    editor = st->buffer;
    gtk_text_buffer_set_text(editor, ON_DISK, -1);
    st->current_file = g_strdup(program);
    st->dirty = FALSE;
    GtkWidget *plus = find(win, "new-program");

    /* + with changes asks, and Cancel keeps them */
    type_something();
    click(plus);
    CHECK(editor_is(TYPED));
    click(answer("Cancel"));
    CHECK(editor_is(TYPED));

    /* Save writes the file, then starts the new program */
    click(plus);
    click(answer("Save"));
    char *saved = NULL;
    g_file_get_contents(program, &saved, NULL, NULL);
    CHECK(g_strcmp0(saved, TYPED) == 0);
    CHECK(editor_is(mode_template(MODE_NQC)));

    /* Nothing to lose: no question */
    click(plus);
    CHECK(answer("Cancel") == NULL);

    /* New in the menu and Open ask too */
    type_something();
    click(button(win, "New"));
    CHECK(editor_is(TYPED));
    click(answer("Don't save"));
    CHECK(editor_is(mode_template(MODE_NQC)));
    type_something();
    click(button(win, "Open…"));
    CHECK(answer("Don't save") != NULL);
    click(answer("Cancel"));
    CHECK(editor_is(TYPED));

    /* Closing still asks, and Don't save closes */
    gtk_window_close(GTK_WINDOW(win));
    settle();
    CHECK(gtk_widget_get_mapped(win));
    finished = 1;
    click(answer("Don't save"));
    return G_SOURCE_REMOVE;
}

static void on_activate(GtkApplication *app, gpointer data) {
    activate(app, data);
    g_timeout_add(800, run_checks, app);
}

int main(void) {
    char *cfg = g_dir_make_tmp("bc-unsaved-XXXXXX", NULL);   /* never the real settings */
    g_setenv("XDG_CONFIG_HOME", cfg, TRUE);
    g_setenv("LANG", "en_US.UTF-8", TRUE);
    program = g_build_filename(cfg, "robot.nqc", NULL);
    g_file_set_contents(program, ON_DISK, -1, NULL);
    char *dir = g_build_filename(cfg, "brickcode-studio", NULL);
    g_mkdir_with_parents(dir, 0755);
    load_app_font();
    GtkApplication *app = gtk_application_new("org.brickcode.UnsavedTest", G_APPLICATION_NON_UNIQUE);
    g_signal_connect(app, "activate", G_CALLBACK(on_activate), NULL);
    g_application_run(G_APPLICATION(app), 0, NULL);
    g_object_unref(app);
    CHECK(finished);
    printf("FAILS %d\n", fails);
    return fails != 0;
}
