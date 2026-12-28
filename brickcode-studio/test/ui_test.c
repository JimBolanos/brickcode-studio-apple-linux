/* Drives the real window and checks the code screen.
 * Needs a display:  xvfb-run ./ui_test
 * cc test/ui_test.c $(pkg-config --cflags --libs gtk4 libusb-1.0 fontconfig) -lm -o ui_test
 */
#define main app_main
#include "../brickcode-studio.c"
#undef main
#include <glib/gstdio.h>

static int fails;
#define CHECK(c) do { if (!(c)) { fails++; printf("FAIL line %d: %s\n", __LINE__, #c); } } while (0)

static GtkWidget *find(GtkWidget *w, const char *name) {
    if (strcmp(gtk_widget_get_name(w), name) == 0) return w;
    for (GtkWidget *c = gtk_widget_get_first_child(w); c; c = gtk_widget_get_next_sibling(c)) {
        GtkWidget *r = find(c, name);
        if (r) return r;
    }
    return NULL;
}

/* A button, found by the text on it. */
static GtkWidget *button(GtkWidget *w, const char *text) {
    if (GTK_IS_BUTTON(w) && g_strcmp0(gtk_button_get_label(GTK_BUTTON(w)), text) == 0) return w;
    for (GtkWidget *c = gtk_widget_get_first_child(w); c; c = gtk_widget_get_next_sibling(c)) {
        GtkWidget *r = button(c, text);
        if (r) return r;
    }
    return NULL;
}

/* A label with this text somewhere under w. */
static gboolean label(GtkWidget *w, const char *text) {
    if (GTK_IS_LABEL(w) && g_strcmp0(gtk_label_get_text(GTK_LABEL(w)), text) == 0) return TRUE;
    for (GtkWidget *c = gtk_widget_get_first_child(w); c; c = gtk_widget_get_next_sibling(c))
        if (label(c, text)) return TRUE;
    return FALSE;
}

static void settle(void) {
    gint64 end = g_get_monotonic_time() + 400 * 1000;
    while (g_get_monotonic_time() < end) g_main_context_iteration(NULL, FALSE);
}

#define W(n)      find(win, n)
#define CLICK(w)  do { GtkWidget *b_ = (w); CHECK(b_ != NULL); \
                       if (b_) g_signal_emit_by_name(b_, "clicked"); settle(); } while (0)
#define SHOWN(n)  (W(n) && gtk_widget_get_mapped(W(n)))

static const char *screen(GtkWidget *win) {
    GtkWidget *s = W("screens");
    return s ? gtk_stack_get_visible_child_name(GTK_STACK(s)) : "";
}

static gboolean has_buttons(GtkWidget *root, const char *const *names) {
    gboolean ok = root != NULL;
    for (int i = 0; root && names[i]; i++)
        if (!button(root, names[i])) { printf("   missing button: %s\n", names[i]); ok = FALSE; }
    return ok;
}

/* Opens a tool from its panel and checks the window wears the screen's style. */
static void check_tool_window(GtkWidget *win, const char *panel, const char *tool) {
    CLICK(W(panel) ? button(W(panel), tool) : NULL);
    GListModel *tops = gtk_window_get_toplevels();
    GtkWindow *opened = NULL;
    for (guint i = 0; i < g_list_model_get_n_items(tops); i++) {
        GtkWindow *t = g_list_model_get_item(tops, i);
        g_object_unref(t);
        if (GTK_WIDGET(t) != win && gtk_widget_get_mapped(GTK_WIDGET(t))) opened = t;
    }
    if (!opened || !gtk_window_get_child(opened) ||
        !gtk_widget_has_css_class(gtk_window_get_child(opened), "editor")) {
        fails++;
        printf("FAIL tool window without the style: %s\n", tool);
    }
    if (opened) gtk_window_destroy(opened);
    settle();
}

/* The middle of one color inside the drawing, left of or right of split. */
static gboolean find_color(cairo_surface_t *img, guint32 rgb, int x0, int x1,
                           double *x, double *y) {
    const guchar *d = cairo_image_surface_get_data(img);
    int h = cairo_image_surface_get_height(img), stride = cairo_image_surface_get_stride(img);
    double sx = 0, sy = 0; int n = 0;
    for (int j = 0; j < h; j++)
        for (int i = x0; i < x1; i++)
            if ((((const guint32 *)(d + j * stride))[i] & 0xFFFFFF) == rgb) { sx += i; sy += j; n++; }
    if (!n) return FALSE;
    *x = sx / n; *y = sy / n;
    return TRUE;
}

/* NXT Screen: a click lands on the button that is drawn there. */
static void check_screen_keys(void) {
    cairo_surface_t *img = cairo_image_surface_create(CAIRO_FORMAT_ARGB32, 520, 700);
    cairo_t *cr = cairo_create(img);
    ScreenState s = {0};
    screen_draw(NULL, cr, 520, 700, &s);
    cairo_destroy(cr);
    cairo_surface_flush(img);
    double x, y;
    CHECK(find_color(img, 0xEF8019, 0, 520, &x, &y) && screen_key_at(520, 700, x, y) == 2);
    CHECK(find_color(img, 0xC3C6CB, 0, 260, &x, &y) && screen_key_at(520, 700, x, y) == 1);
    CHECK(find_color(img, 0xC3C6CB, 260, 520, &x, &y) && screen_key_at(520, 700, x, y) == 3);
    CHECK(find_color(img, 0x8E9196, 0, 520, &x, &y) && screen_key_at(520, 700, x, y) == 4);
    CHECK(screen_key_at(520, 700, 5, 5) == 0);
    cairo_surface_destroy(img);
}

/* Datalog is also in the console bar, beside Clear: one press reads the RCX
 * through a stand-in nqc and the two Save buttons appear next to it. */
static void check_datalog_button(GtkWidget *win) {
    char *bin = g_dir_make_tmp("dlog-XXXXXX", NULL);
    char *fake = g_build_filename(bin, "nqc", NULL);
    g_file_set_contents(fake, "#!/bin/sh\necho 'Sensor 1: 45'\n", -1, NULL);
    g_chmod(fake, 0755);
    char *old = g_strdup(g_getenv("PATH"));
    char *path = g_strdup_printf("%s:%s", bin, old);
    g_setenv("PATH", path, TRUE);

    CHECK(SHOWN("datalog-read"));
    CLICK(W("console-toggle"));
    CHECK(!SHOWN("console-text"));
    CLICK(W("datalog-read"));
    CHECK(SHOWN("console-text"));               /* the data has to be seen */
    CHECK(SHOWN("save-csv"));
    CHECK(SHOWN("save-text"));

    GtkWidget *target = W("target");            /* only an RCX has a datalog */
    CHECK(target != NULL);
    for (guint i = 0; target && i < 4; i++) {
        gtk_drop_down_set_selected(GTK_DROP_DOWN(target), i);
        settle();
        CHECK(SHOWN("datalog-read") == (i < 2));
    }
    if (target) gtk_drop_down_set_selected(GTK_DROP_DOWN(target), 0);
    settle();

    g_setenv("PATH", old, TRUE);
    g_remove(fake);
    g_rmdir(bin);
    g_free(path); g_free(old); g_free(fake); g_free(bin);
}

static void run_checks(GtkApplication *app) {
    GtkWidget *win = GTK_WIDGET(gtk_application_get_active_window(app));
    settle();

    /* From the Dashboard into the RCX code screen */
    CHECK(g_strcmp0(screen(win), "home") == 0);
    /* The Dashboard keeps its status strip, compiler line included */
    CHECK(W("status-bar") && label(W("status-bar"), MODES[0].subtitle));
    CLICK(button(win, "CODE"));
    CHECK(g_strcmp0(screen(win), "code") == 0);

    /* The code screen has its own bars: no bottom menu, no status strip */
    CHECK(!SHOWN("bottom-nav"));
    CHECK(!SHOWN("status-bar"));
    CHECK(SHOWN("bottom-bar"));

    /* Console: open by default, the tab closes and opens it, the tab stays */
    CHECK(SHOWN("console-text"));
    CLICK(W("console-toggle"));
    CHECK(!SHOWN("console-text"));
    CHECK(SHOWN("console-toggle"));
    CLICK(W("console-toggle"));
    CHECK(SHOWN("console-text"));
    CHECK(W("console-status") &&
          g_strcmp0(gtk_label_get_text(GTK_LABEL(W("console-status"))), "Ready.") == 0);

    /* Run and Download ready, Stop waits for something to cancel */
    CHECK(W("run") && gtk_widget_get_sensitive(W("run")));
    CHECK(W("download") && gtk_widget_get_sensitive(W("download")));
    CHECK(W("stop") && !gtk_widget_get_sensitive(W("stop")));

    /* NQC: program slot at the bottom, RCX tools */
    CHECK(SHOWN("slot"));
    CHECK(!SHOWN("port"));
    static const char *const rcx[] = { "Remote", "VLL", "Datalog", "Firmware…", "Test brick",
        "Test tools", "Run program", "Clear brick", "IR near", "IR far", NULL };
    CHECK(has_buttons(W("tools-nqc"), rcx));
    GtkWidget *tools = W("tools-button");
    CHECK(tools && GTK_IS_MENU_BUTTON(tools));
    if (tools) {
        gtk_menu_button_popup(GTK_MENU_BUTTON(tools));
        settle();
        CHECK(SHOWN("tools-nqc"));
        CHECK(!SHOWN("tools-nxc"));
        gtk_menu_button_popdown(GTK_MENU_BUTTON(tools));
        settle();
    }
    GtkWidget *settings = W("settings-button");
    CHECK(settings && GTK_IS_MENU_BUTTON(settings));
    if (settings) {
        gtk_menu_button_popup(GTK_MENU_BUTTON(settings));
        settle();
        CHECK(SHOWN("settings-nqc"));
        CHECK(!SHOWN("settings-nxc"));
        gtk_menu_button_popdown(GTK_MENU_BUTTON(settings));
        settle();
    }
    CHECK(W("brick-button") != NULL);
    check_tool_window(win, "tools-nqc", "Remote");
    check_tool_window(win, "tools-nqc", "VLL");
    check_tool_window(win, "tools-nqc", "Firmware…");
    check_datalog_button(win);

    /* NXC: port at the bottom, NXT tools and settings */
    CLICK(button(win, "NXC  ·  NXT") ? button(win, "NXC  ·  NXT") : button(win, MODES[1].name));
    CHECK(SHOWN("port"));
    CHECK(!SHOWN("slot"));
    CHECK(!SHOWN("datalog-read"));
    static const char *const nxt[] = { "NXT Explorer", "NXT Screen", "NXT datalog",
        "Test NXT", "Test tools", NULL };
    CHECK(has_buttons(W("tools-nxc"), nxt));
    if (tools) {
        gtk_menu_button_popup(GTK_MENU_BUTTON(tools));
        settle();
        CHECK(SHOWN("tools-nxc"));
        CHECK(!SHOWN("tools-nqc"));
        gtk_menu_button_popdown(GTK_MENU_BUTTON(tools));
        settle();
    }
    if (settings) {
        gtk_menu_button_popup(GTK_MENU_BUTTON(settings));
        settle();
        CHECK(SHOWN("settings-nxc"));
        CHECK(!SHOWN("settings-nqc"));
        gtk_menu_button_popdown(GTK_MENU_BUTTON(settings));
        settle();
    }

    /* Swapping the starter program is not an unsaved change */
    CHECK(label(win, "untitled"));
    CHECK(!label(win, "untitled •"));

    check_tool_window(win, "tools-nxc", "NXT Explorer");
    check_tool_window(win, "tools-nxc", "NXT Screen");
    check_screen_keys();

    /* "+" starts a new program */
    GtkWidget *ed = W("editor");
    CHECK(ed != NULL);
    CLICK(W("new-program"));
    if (ed) {
        GtkTextIter a, b;
        GtkTextBuffer *buf = gtk_text_view_get_buffer(GTK_TEXT_VIEW(ed));
        gtk_text_buffer_get_bounds(buf, &a, &b);
        char *t = gtk_text_buffer_get_text(buf, &a, &b, FALSE);
        CHECK(strstr(t, "task main") != NULL);
        g_free(t);
    }

    /* The code screen itself fits a small window (the Dashboard sets its own size) */
    int min_w = 0, min_h = 0;
    GtkWidget *page = gtk_stack_get_child_by_name(GTK_STACK(W("screens")), "code");
    gtk_widget_measure(page, GTK_ORIENTATION_HORIZONTAL, -1, &min_w, NULL, NULL, NULL);
    gtk_widget_measure(page, GTK_ORIENTATION_VERTICAL, min_w, &min_h, NULL, NULL, NULL);
    CHECK(min_w <= 900 && min_h <= 500);

    /* The house goes to the Dashboard and its menu comes back */
    CLICK(W("home-button"));
    CHECK(g_strcmp0(screen(win), "home") == 0);
    CHECK(SHOWN("bottom-nav"));
    CHECK(SHOWN("status-bar"));

    /* About moved into the file menu */
    CLICK(button(win, "CODE"));
    CLICK(button(win, "About BrickCode Studio"));
    CHECK(g_strcmp0(screen(win), "about") == 0);
    CHECK(SHOWN("bottom-nav"));

    /* Spanish reaches the new buttons */
    CLICK(button(win, "CODE"));
    GtkWidget *lang = W("language");
    CHECK(lang != NULL);
    if (lang) {
        gtk_drop_down_set_selected(GTK_DROP_DOWN(lang), 1);
        settle();
        CHECK(W("tools-nqc") && button(W("tools-nqc"), "Ejecutar programa"));
        CHECK(W("datalog-read") && button(W("datalog-read"), "Datalog"));   /* same name in both */
        CLICK(W("new-program"));
        CHECK(label(win, "sin título"));
        CLICK(button(win, "NQC  ·  RCX / Scout"));
        CLICK(button(win, "NXC  ·  NXT"));
        CHECK(label(win, "sin título"));
        gtk_drop_down_set_selected(GTK_DROP_DOWN(lang), 0);
        settle();
    }

    /* Remote and Firmware wear the app's icon, not an older drawing of it */
    cairo_surface_t *in_window = cairo_image_surface_create(CAIRO_FORMAT_ARGB32, 64, 64);
    cairo_surface_t *logo = cairo_image_surface_create(CAIRO_FORMAT_ARGB32, 64, 64);
    cairo_t *a = cairo_create(in_window), *b = cairo_create(logo);
    icon_draw_cb(NULL, a, 64, 64, NULL);
    bk_draw_logo(b, 64, 64);
    cairo_surface_flush(in_window);
    cairo_surface_flush(logo);
    CHECK(memcmp(cairo_image_surface_get_data(in_window), cairo_image_surface_get_data(logo),
                 64 * cairo_image_surface_get_stride(logo)) == 0);
    cairo_destroy(a);
    cairo_destroy(b);
    cairo_surface_destroy(in_window);
    cairo_surface_destroy(logo);

    printf("FAILS %d\n", fails);
    g_application_quit(G_APPLICATION(app));
}

static gboolean start_checks(gpointer app) { run_checks(app); return G_SOURCE_REMOVE; }
static void on_activate(GtkApplication *app, gpointer data) {
    activate(app, data);
    g_timeout_add(800, start_checks, app);
}

int main(void) {
    char *cfg = g_dir_make_tmp("bc-ui-XXXXXX", NULL);   /* never the real settings */
    g_setenv("XDG_CONFIG_HOME", cfg, TRUE);
    g_setenv("LANG", "en_US.UTF-8", TRUE);
    load_app_font();
    GtkApplication *app = gtk_application_new("org.brickcode.UiTest", G_APPLICATION_NON_UNIQUE);
    g_signal_connect(app, "activate", G_CALLBACK(on_activate), NULL);
    g_application_run(G_APPLICATION(app), 0, NULL);
    g_object_unref(app);
    return fails != 0;
}
