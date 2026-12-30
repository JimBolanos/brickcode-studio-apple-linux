/* The Watch window of the NXT and the RCX: the reply decoding, then the real
 * window against a stand-in NXT and a stand-in nqc.
 * Needs a display:  xvfb-run ./watch_test [folder for screenshots]
 * cc test/watch_test.c $(pkg-config --cflags --libs gtk4 libusb-1.0 fontconfig) -lm -o watch_test
 */
#define main app_main
#include "../brickcode-studio.c"
#undef main
#include <glib/gstdio.h>

static int fails;
#define CHECK(c) do { if (!(c)) { fails++; printf("FAIL line %d: %s\n", __LINE__, #c); } } while (0)
#define SAYS(r, v) CHECK(strcmp((r).value, v) == 0)

static void put16(guint8 *p, int v) { p[0] = v & 0xFF; p[1] = (v >> 8) & 0xFF; }

static void nxt_input_reply(guint8 *rep, int type, int raw, int scaled) {
    memset(rep, 0, 16);
    rep[0] = 0x02; rep[1] = 0x07; rep[4] = 1; rep[6] = type;
    put16(rep + 8, raw); put16(rep + 12, scaled);
}

static void decoding(void) {
    guint8 rep[25];
    WatchReading r;
    nxt_input_reply(rep, 1, 183, 1);      watch_nxt_input(rep, -1, &r);  SAYS(r, "Pressed");
    nxt_input_reply(rep, 1, 1023, 0);     watch_nxt_input(rep, -1, &r);  SAYS(r, "Released");
    nxt_input_reply(rep, 5, 500, 48);     watch_nxt_input(rep, -1, &r);  SAYS(r, "48 %");
    nxt_input_reply(rep, 7, 500, 12);     watch_nxt_input(rep, -1, &r);  SAYS(r, "12 %");
    nxt_input_reply(rep, 13, 500, 5);     watch_nxt_input(rep, -1, &r);  SAYS(r, "Red");
    nxt_input_reply(rep, 0, 1023, 1023);  watch_nxt_input(rep, -1, &r);  SAYS(r, "\u2014");
    nxt_input_reply(rep, 11, 0, 0);       watch_nxt_input(rep, 23, &r);  SAYS(r, "23 cm");
    watch_nxt_input(rep, 255, &r);        SAYS(r, "\u2014");

    memset(rep, 0, 25);
    rep[0] = 0x02; rep[1] = 0x06;
    rep[21] = 0xA6; rep[22] = 0xFF; rep[23] = 0xFF; rep[24] = 0xFF;   /* -90 */
    watch_nxt_motor(rep, &r);             SAYS(r, "-90\u00b0"); CHECK(r.level == -90);
    rep[4] = 75; rep[8] = 0x20;
    watch_nxt_motor(rep, &r);             CHECK(strstr(r.detail, "75") != NULL);

    watch_rcx_input(1, 1, &r);            SAYS(r, "Pressed");
    watch_rcx_input(1, 0, &r);            SAYS(r, "Released");
    watch_rcx_input(1, 50, &r);           SAYS(r, "Pressed");       /* raw mode */
    watch_rcx_input(3, 48, &r);           SAYS(r, "48 %");
    watch_rcx_input(4, -12, &r);          SAYS(r, "-12");
    watch_rcx_input(2, 235, &r);          SAYS(r, "23.5\u00b0");
    watch_rcx_input(0, 1023, &r);         SAYS(r, "1023");

    watch_rcx_motor(0x87, &r);            SAYS(r, "On");    CHECK(strstr(r.detail, "reverse"));
    watch_rcx_motor(0x8F, &r);            CHECK(strstr(r.detail, "forward") && strstr(r.detail, "7"));
    watch_rcx_motor(0x4F, &r);            SAYS(r, "Off");
    watch_rcx_motor(0x0F, &r);            SAYS(r, "Float");

    int v[3];
    CHECK(watch_rcx_numbers("3c 00 \na6 ff \n01 00 \n", v, 3) && v[0] == 60 && v[1] == -90);
    CHECK(!watch_rcx_numbers("3c 00 \n", v, 3));
    CHECK(!watch_rcx_numbers("No reply from RCX\n", v, 1));

    int pending[3] = { 1, -1, -1 };          /* port 1: touch */
    GPtrArray *a = g_ptr_array_new_with_free_func(g_free);
    watch_rcx_args(a, pending);
    g_ptr_array_add(a, NULL);
    char *line = g_strjoinv(" ", (char **)a->pdata);
    CHECK(g_str_has_prefix(line, "-raw 320001 -raw 420020 -raw 120900 -raw 120a00 -raw 120901"));
    CHECK(g_str_has_suffix(line, "-raw 120300 -raw 120301 -raw 120302 -raw 30"));
    CHECK(pending[0] == -1);
    g_free(line);
    g_ptr_array_free(a, TRUE);
}

/* ---- a stand-in NXT ---- */
static int running, sent_modes[4], ls_writes;

static gboolean fake_io(libusb_device_handle *h, const guint8 *q, int n,
                        guint8 *rep, int cap) {
    memset(rep, 0, cap);
    rep[0] = 0x02; rep[1] = q[1];
    switch (q[1]) {
    case 0x11: rep[2] = running ? 0 : 0xEC; break;
    case 0x01: running = 0; break;
    case 0x0B: put16(rep + 3, 7900); break;
    case 0x06: rep[3] = q[2]; if (q[2] == 0) put16(rep + 21, 90); break;
    case 0x05: sent_modes[q[2]] = q[3]; break;
    case 0x07:
        if (q[2] == 0) nxt_input_reply(rep, 1, 100, 1);
        else nxt_input_reply(rep, sent_modes[q[2]], 1023, 0);
        break;
    case 0x0F: ls_writes++; break;
    case 0x10: rep[3] = 1; rep[4] = 23; break;
    default: break;
    }
    return TRUE;
}

static libusb_device_handle *fake_open(libusb_context *ctx) {
    return (libusb_device_handle *)&running;      /* never dereferenced */
}

static void fake_close(libusb_device_handle *h) {}

/* A button, found by the text on it. */
static GtkWidget *button(GtkWidget *w, const char *text) {
    if (!w) return NULL;
    if (GTK_IS_BUTTON(w)) {
        GtkWidget *c = gtk_button_get_child(GTK_BUTTON(w));
        if (c && GTK_IS_LABEL(c) && strcmp(gtk_label_get_text(GTK_LABEL(c)), text) == 0) return w;
    }
    for (GtkWidget *c = gtk_widget_get_first_child(w); c; c = gtk_widget_get_next_sibling(c)) {
        GtkWidget *r = button(c, text);
        if (r) return r;
    }
    return NULL;
}

static GtkWidget *find(GtkWidget *w, const char *name) {
    if (strcmp(gtk_widget_get_name(w), name) == 0) return w;
    for (GtkWidget *c = gtk_widget_get_first_child(w); c; c = gtk_widget_get_next_sibling(c)) {
        GtkWidget *r = find(c, name);
        if (r) return r;
    }
    return NULL;
}

static void wait_ms(int ms) {
    gint64 end = g_get_monotonic_time() + ms * 1000;
    while (g_get_monotonic_time() < end) g_main_context_iteration(NULL, FALSE);
}

static const char *text(GtkWindow *w, const char *name) {
    GtkWidget *l = find(GTK_WIDGET(w), name);
    return l && GTK_IS_LABEL(l) ? gtk_label_get_text(GTK_LABEL(l)) : "(none)";
}

static const char *shots;

static void shot(GtkWindow *win, const char *name) {
    if (!shots) return;
    wait_ms(300);
    int w = gtk_widget_get_width(GTK_WIDGET(win)), h = gtk_widget_get_height(GTK_WIDGET(win));
    GdkPaintable *p = gtk_widget_paintable_new(GTK_WIDGET(win));
    GtkSnapshot *s = gtk_snapshot_new();
    gdk_paintable_snapshot(p, s, w, h);
    GskRenderNode *node = gtk_snapshot_free_to_node(s);
    if (node) {
        GdkTexture *t = gsk_renderer_render_texture(
            gtk_native_get_renderer(GTK_NATIVE(win)), node, NULL);
        char *path = g_build_filename(shots, name, NULL);
        gdk_texture_save_to_png(t, path);
        g_free(path);
        g_object_unref(t);
        gsk_render_node_unref(node);
    }
    g_object_unref(p);
}

static GtkWindow *newest(void) {
    GListModel *tops = gtk_window_get_toplevels();
    GtkWindow *found = NULL;
    for (guint i = 0; i < g_list_model_get_n_items(tops); i++) {
        GtkWindow *t = g_list_model_get_item(tops, i);
        g_object_unref(t);
        if (g_strcmp0(gtk_widget_get_name(GTK_WIDGET(t)), "watch") == 0 &&
            gtk_widget_get_mapped(GTK_WIDGET(t))) found = t;
    }
    return found;
}

static void on_test(GtkApplication *app, gpointer data) {
    activate(app, NULL);
    wait_ms(500);
    GtkWindow *main_win = gtk_application_get_active_window(app);
    GtkWidget *win = GTK_WIDGET(main_win);
    GtkWidget *nxt_btn = button(find(win, "tools-nxc"), "NXT Watch");
    GtkWidget *rcx_btn = button(find(win, "tools-nqc"), "Watch");
    CHECK(nxt_btn && rcx_btn);
    if (!nxt_btn || !rcx_btn) goto out;

    /* NXT */
    watch_io = fake_io;
    watch_usb_open = fake_open;
    watch_usb_close = fake_close;
    g_signal_emit_by_name(nxt_btn, "clicked");
    wait_ms(700);
    GtkWindow *w = newest();
    CHECK(w != NULL);
    if (!w) goto out;
    CHECK(strcmp(text(w, "watch-value-A"), "90\u00b0") == 0);
    CHECK(strcmp(text(w, "watch-value-1"), "Pressed") == 0);
    CHECK(strcmp(text(w, "watch-value-4"), "\u2014") == 0);
    gtk_drop_down_set_selected(GTK_DROP_DOWN(find(GTK_WIDGET(w), "watch-type-4")), 5);
    wait_ms(700);
    CHECK(sent_modes[3] == 0x0B && ls_writes > 1);
    CHECK(strcmp(text(w, "watch-value-4"), "23 cm") == 0);
    shot(w, "watch-nxt.png");
    running = 1;                             /* a program starts on the NXT */
    wait_ms(500);
    GtkWidget *stop = find(GTK_WIDGET(w), "watch-stop");
    CHECK(stop && gtk_widget_get_mapped(stop));
    if (stop) g_signal_emit_by_name(stop, "clicked");
    wait_ms(500);
    CHECK(!running && !gtk_widget_get_mapped(stop));
    gtk_window_close(w);
    wait_ms(300);
    CHECK(newest() == NULL);
    CHECK(sent_modes[3] == 0);               /* the sensor we set up is let go */

    /* RCX: a stand-in nqc answers each query, in order */
    char *bin = g_dir_make_tmp("watch-XXXXXX", NULL);
    char *fake = g_build_filename(bin, "nqc", NULL);
    g_file_set_contents(fake,
        "#!/bin/sh\necho \"$@\" >> \"$(dirname \"$0\")/log\"\n"
        "for a in \"$@\"; do case $a in\n"
        " 120900) echo '01 00 ';; 120a00) echo '01 00 ';;\n"
        " 120901) echo '30 00 ';; 120a01) echo '03 00 ';;\n"
        " 120902) echo 'ff 03 ';; 120a02) echo '00 00 ';;\n"
        " 120300) echo '8f 00 ';; 120301|120302) echo '00 00 ';;\n"
        " 30) echo '10 20 ';; esac; done\n", -1, NULL);
    g_chmod(fake, 0755);
    char *path = g_strdup_printf("%s:%s", bin, g_getenv("PATH"));
    g_setenv("PATH", path, TRUE);
    g_signal_emit_by_name(rcx_btn, "clicked");
    wait_ms(1200);
    w = newest();
    CHECK(w != NULL);
    if (!w) goto out;
    CHECK(strcmp(text(w, "watch-value-1"), "Pressed") == 0);
    CHECK(strcmp(text(w, "watch-value-2"), "48 %") == 0);
    CHECK(strcmp(text(w, "watch-value-A"), "On") == 0);
    gtk_drop_down_set_selected(GTK_DROP_DOWN(find(GTK_WIDGET(w), "watch-type-3")), 3);
    wait_ms(900);
    char *log = g_build_filename(bin, "log", NULL), *got = NULL;
    g_file_get_contents(log, &got, NULL, NULL);
    CHECK(got && strstr(got, "-raw 320204 -raw 4202e0"));
    shot(w, "watch-rcx.png");
    g_file_set_contents(fake, "#!/bin/sh\necho 'No reply from RCX' >&2\nexit 1\n", -1, NULL);
    wait_ms(900);
    CHECK(strstr(text(w, "watch-status"), "does not answer") != NULL);
    gtk_window_close(w);
    wait_ms(300);
    CHECK(newest() == NULL);
out:
    printf(fails ? "watch_test: %d failures\n" : "watch_test: OK\n", fails);
    g_application_quit(G_APPLICATION(app));
}

int main(int argc, char **argv) {
    char *cfg = g_dir_make_tmp("bc-watch-XXXXXX", NULL);   /* never the real settings */
    g_setenv("XDG_CONFIG_HOME", cfg, TRUE);
    g_setenv("LANG", "en_US.UTF-8", TRUE);
    shots = argc > 1 ? argv[1] : NULL;
    load_app_font();
    decoding();
    GtkApplication *app = gtk_application_new("org.brickcode.WatchTest", G_APPLICATION_NON_UNIQUE);
    g_signal_connect(app, "activate", G_CALLBACK(on_test), NULL);
    g_application_run(G_APPLICATION(app), 0, NULL);
    g_object_unref(app);
    return fails != 0;
}
