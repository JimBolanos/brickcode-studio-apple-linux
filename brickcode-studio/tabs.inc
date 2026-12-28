/* Editor tabs. Each tab keeps its own buffer, file, language and unsaved mark.
 * The tab in front lives in st->buffer, current_file, mode and dirty, as the
 * rest of the app expects; its Tab is brought up to date when it is left. */

typedef struct {
    GtkTextBuffer *buffer;
    char *file;
    Mode mode;
    gboolean dirty;
} Tab;

#define TAB(st, i) ((Tab *)g_ptr_array_index((st)->tabs, (i)))

static const char *tab_file(AppState *st, guint i) {
    return i == st->tab ? st->current_file : TAB(st, i)->file;
}

static gboolean tab_dirty(AppState *st, guint i) {
    return i == st->tab ? st->dirty : TAB(st, i)->dirty;
}

static void tab_free(gpointer p) {
    Tab *t = p;
    g_free(t->file);
    g_object_unref(t->buffer);
    g_free(t);
}

/* What a program on disk is written for: its extension says so. */
static Mode file_mode(const char *path, Mode otherwise) {
    if (!path) return otherwise;
    if (g_str_has_suffix(path, ".nqc") || g_str_has_suffix(path, ".nqh")) return MODE_NQC;
    if (g_str_has_suffix(path, ".nxc") || g_str_has_suffix(path, ".nxh")) return MODE_NXC;
    return otherwise;
}

static void tab_stash(AppState *st) {
    Tab *t = TAB(st, st->tab);
    t->file = g_steal_pointer(&st->current_file);
    t->mode = file_mode(t->file, st->mode);
    t->dirty = st->dirty;
}

static void tab_load(AppState *st, guint i) {
    Tab *t = TAB(st, i);
    st->tab = i;
    st->buffer = t->buffer;
    st->current_file = g_steal_pointer(&t->file);
    st->dirty = t->dirty;
    st->mode = t->mode;    /* first, so the selector does not swap the starter */
    gtk_text_view_set_buffer(st->editor, t->buffer);
    gtk_drop_down_set_selected(GTK_DROP_DOWN(st->mode_dropdown), t->mode);
    highlight_buffer(st);
    update_line_numbers(st);
    update_title(st);
}

static void show_tab(AppState *st, guint i) {
    if (i == st->tab) return;
    tab_stash(st);
    tab_load(st, i);
}

/* A new tab at the end, holding the starter of the current language. */
static guint add_tab(AppState *st) {
    Tab *t = g_new0(Tab, 1);
    t->mode = st->mode;
    t->buffer = gtk_text_buffer_new(gtk_text_buffer_get_tag_table(st->buffer));
    gtk_text_buffer_set_text(t->buffer, starter_for(st, t->mode), -1);
    g_signal_connect(t->buffer, "changed", G_CALLBACK(on_buffer_changed), st);
    g_ptr_array_add(st->tabs, t);
    return st->tabs->len - 1;
}

static void remove_tab(AppState *st, guint i) {
    if (st->tabs->len == 1) add_tab(st);      /* there is always one */
    if (i == st->tab) show_tab(st, i + 1 < st->tabs->len ? i + 1 : i - 1);
    g_ptr_array_remove_index(st->tabs, i);
    if (st->tab > i) st->tab--;
    update_title(st);
}

static void close_current_tab(AppState *st) {
    remove_tab(st, st->tab);
}

static void new_tab(AppState *st) {
    show_tab(st, add_tab(st));
}

/* The brick changed under a program of the other one, which its compiler
 * cannot take: bring a tab of this language forward, or open one. */
static void leave_foreign_file(AppState *st) {
    if (file_mode(st->current_file, st->mode) == st->mode) return;
    for (guint i = 0; i < st->tabs->len; i++)
        if (i != st->tab && file_mode(TAB(st, i)->file, TAB(st, i)->mode) == st->mode) {
            show_tab(st, i);
            return;
        }
    new_tab(st);
}

static void new_file_cb(GtkButton *btn, gpointer user_data) {
    new_tab(user_data);
}

/* Shows `path`, reusing its tab or an untouched one. FALSE if it cannot be
 * read as text: loading it and saving would damage the file. */
static gboolean open_path(AppState *st, const char *path) {
    for (guint i = 0; i < st->tabs->len; i++)
        if (g_strcmp0(tab_file(st, i), path) == 0) {
            show_tab(st, i);
            return TRUE;
        }

    char *contents = NULL;
    gsize len = 0;
    if (!g_file_get_contents(path, &contents, &len, NULL)) return FALSE;
    if (!g_utf8_validate(contents, len, NULL)) {
        char msg[600];
        snprintf(msg, sizeof msg, T("Not opened, it is not UTF-8 text: %s"), path);
        log_output(st, msg, "err");
        g_free(contents);
        return FALSE;
    }
    if (st->current_file || st->dirty) new_tab(st);
    mode_from_path(st, path);              /* auto language from extension */
    gtk_text_buffer_begin_irreversible_action(st->buffer);
    gtk_text_buffer_set_text(st->buffer, contents, len);
    gtk_text_buffer_end_irreversible_action(st->buffer);
    g_free(st->current_file);
    st->current_file = g_strdup(path);
    st->dirty = FALSE;
    update_title(st);
    g_free(contents);
    return TRUE;
}

/* ---- The tab bar ---- */

static void tab_select_cb(GtkButton *btn, gpointer user_data) {
    show_tab(user_data, GPOINTER_TO_UINT(g_object_get_data(G_OBJECT(btn), "tab")));
}

/* Saved tabs just go; an unsaved one is brought forward and asks first. */
static void tab_close_cb(GtkButton *btn, gpointer user_data) {
    AppState *st = user_data;
    guint i = GPOINTER_TO_UINT(g_object_get_data(G_OBJECT(btn), "tab"));
    if (!tab_dirty(st, i)) {
        remove_tab(st, i);
        return;
    }
    show_tab(st, i);
    unless_unsaved(st, close_current_tab);
}

static void tab_button_set(AppState *st, GtkWidget *b, const char *name, guint i,
                           GCallback cb) {
    char *id = g_strdup_printf(name, i);
    gtk_widget_set_name(b, id);
    g_free(id);
    g_object_set_data(G_OBJECT(b), "tab", GUINT_TO_POINTER(i));
    if (cb) g_signal_connect(b, "clicked", cb, st);
}

static char *tab_label(AppState *st, guint i) {
    const char *file = tab_file(st, i);
    char *base = file ? g_path_get_basename(file) : g_strdup(T("untitled"));
    char *shown = g_strdup_printf("%s%s", base, tab_dirty(st, i) ? " •" : "");
    g_free(base);
    return shown;
}

static GtkWidget *tab_close_button(void) {
    GtkWidget *x = gtk_button_new_with_label("×");
    gtk_widget_add_css_class(x, "tab-x");
    gtk_widget_set_valign(x, GTK_ALIGN_CENTER);
    gtk_widget_set_tooltip_text(x, "Close tab");
    return x;
}

/* A tab that is not in front: click to show it, × to close it. */
static GtkWidget *tab_chip_new(AppState *st, guint i) {
    GtkWidget *chip = gtk_box_new(GTK_ORIENTATION_HORIZONTAL, 0);
    gtk_widget_add_css_class(chip, "tab-chip");
    gtk_widget_add_css_class(chip, "tab-idle");

    GtkWidget *face = gtk_box_new(GTK_ORIENTATION_HORIZONTAL, 8);
    GtkWidget *pill = gtk_label_new(MODES[TAB(st, i)->mode].badge);
    gtk_widget_add_css_class(pill, "lang-pill");
    char *text = tab_label(st, i);
    GtkWidget *name = (gtk_label_new)(text);  /* a file name: not translated */
    g_free(text);
    gtk_widget_add_css_class(name, "filename-label");
    gtk_label_set_ellipsize(GTK_LABEL(name), PANGO_ELLIPSIZE_MIDDLE);
    gtk_label_set_width_chars(GTK_LABEL(name), MIN((int)g_utf8_strlen(
        gtk_label_get_text(GTK_LABEL(name)), -1), 10));
    gtk_label_set_max_width_chars(GTK_LABEL(name), 18);
    gtk_box_append(GTK_BOX(face), pill);
    gtk_box_append(GTK_BOX(face), name);

    GtkWidget *select = gtk_button_new();
    gtk_button_set_child(GTK_BUTTON(select), face);
    gtk_widget_add_css_class(select, "tab-select");
    tab_button_set(st, select, "tab-%u", i, G_CALLBACK(tab_select_cb));

    GtkWidget *x = tab_close_button();
    tab_button_set(st, x, "close-tab-%u", i, G_CALLBACK(tab_close_cb));

    gtk_box_append(GTK_BOX(chip), select);
    gtk_box_append(GTK_BOX(chip), x);
    return chip;
}

/* Keeps the tab in front visible when there are more tabs than room. */
static gboolean tab_scroll_idle(gpointer data) {
    AppState *st = data;
    GtkWidget *scroller = gtk_widget_get_ancestor(st->tab_bar, GTK_TYPE_SCROLLED_WINDOW);
    graphene_rect_t r;
    if (scroller && gtk_widget_compute_bounds(st->tab_chip, st->tab_bar, &r))
        gtk_adjustment_clamp_page(
            gtk_scrolled_window_get_hadjustment(GTK_SCROLLED_WINDOW(scroller)),
            r.origin.x, r.origin.x + r.size.width);
    st->tab_scroll = 0;
    return G_SOURCE_REMOVE;
}

/* The chip in front is built once (it holds the ⋮ menu); the others are
 * rebuilt around it. */
static void render_tabs(AppState *st) {
    if (!st->tabs || !st->tab_bar) return;
    GtkWidget *c = gtk_widget_get_first_child(st->tab_bar);
    while (c) {
        GtkWidget *next = gtk_widget_get_next_sibling(c);
        if (gtk_widget_has_css_class(c, "tab-idle"))
            gtk_box_remove(GTK_BOX(st->tab_bar), c);
        c = next;
    }
    GtkWidget *prev = NULL;
    for (guint i = 0; i < st->tabs->len; i++) {
        GtkWidget *chip;
        if (i == st->tab) {
            chip = st->tab_chip;
            gtk_box_reorder_child_after(GTK_BOX(st->tab_bar), chip, prev);
        } else {
            chip = tab_chip_new(st, i);
            gtk_box_insert_child_after(GTK_BOX(st->tab_bar), chip, prev);
        }
        prev = chip;
    }
    tab_button_set(st, st->tab_close, "close-tab-%u", st->tab, NULL);
    gtk_label_set_width_chars(GTK_LABEL(st->filename_label), MIN((int)g_utf8_strlen(
        gtk_label_get_text(GTK_LABEL(st->filename_label)), -1), 10));
    if (!st->tab_scroll)
        st->tab_scroll = g_idle_add_full(G_PRIORITY_LOW, tab_scroll_idle, st, NULL);
}

/* ---- Remembered between runs: the tabs that have a file ---- */

static void tabs_save(AppState *st, GKeyFile *kf) {
    GPtrArray *files = g_ptr_array_new();
    int front = 0;
    for (guint i = 0; i < st->tabs->len; i++) {
        const char *file = tab_file(st, i);
        if (!file) continue;
        if (i == st->tab) front = files->len;
        g_ptr_array_add(files, (gpointer)file);
    }
    if (files->len) {
        g_key_file_set_string_list(kf, "tabs", "files",
                                   (const char *const *)files->pdata, files->len);
        g_key_file_set_integer(kf, "tabs", "front", front);
    }
    g_ptr_array_free(files, TRUE);
}

static void tabs_restore(AppState *st, char **files, int front) {
    const char *want = NULL;
    for (int i = 0; files && files[i]; i++) {
        if (open_path(st, files[i]) && (i == front || !want)) want = files[i];
    }
    if (want) open_path(st, want);
}
