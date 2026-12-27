/* The pieces of the NQC / NXC code screen: the round buttons over the editor,
 * the panels they open, and the look of it all. */

#include "icons.inc"

/* Defined further down the app. */
static GtkWidget *menu_item(const char *label, GCallback cb, gpointer data, GtkWidget *popover);
static void nqc_util_cb(GtkButton *btn, gpointer user_data);

/* A round button with an icon; the tooltip says what it does. */
static GtkWidget *round_button(IconKind kind, const char *name, const char *tip) {
    GtkWidget *b = gtk_button_new();
    gtk_button_set_child(GTK_BUTTON(b), icon_new(kind, 24));
    gtk_widget_add_css_class(b, "round-btn");
    gtk_widget_set_name(b, name);
    gtk_widget_set_tooltip_text(b, tip);
    gtk_widget_set_valign(b, GTK_ALIGN_CENTER);
    return b;
}

/* A round button that opens a panel beside it. */
static GtkWidget *panel_button(GtkWidget *face, const char *name, const char *tip,
                               GtkWidget *panel, GtkWidget **pop_out) {
    GtkWidget *b = gtk_menu_button_new();
    gtk_menu_button_set_child(GTK_MENU_BUTTON(b), face);
    gtk_widget_add_css_class(b, "fab");
    gtk_widget_set_name(b, name);
    gtk_widget_set_tooltip_text(b, tip);
    GtkWidget *pop = gtk_popover_new();
    gtk_widget_add_css_class(pop, "editor-pop");
    gtk_popover_set_position(GTK_POPOVER(pop), GTK_POS_LEFT);
    gtk_widget_set_valign(pop, GTK_ALIGN_START);
    gtk_popover_set_child(GTK_POPOVER(pop), panel);
    gtk_menu_button_set_popover(GTK_MENU_BUTTON(b), pop);
    if (pop_out) *pop_out = pop;
    return b;
}

static GtkWidget *tool_column(const char *title) {
    GtkWidget *col = gtk_box_new(GTK_ORIENTATION_VERTICAL, 8);
    gtk_widget_set_size_request(col, 200, -1);
    GtkWidget *l = gtk_label_new(title);
    gtk_widget_add_css_class(l, "tool-title");
    gtk_label_set_xalign(GTK_LABEL(l), 0.0);
    gtk_box_append(GTK_BOX(col), l);
    return col;
}

/* One tool in a panel. The panel closes when it is picked. */
static GtkWidget *tool_button(GtkWidget *col, const char *label, GCallback cb,
                              gpointer data, GtkWidget *pop) {
    GtkWidget *b = menu_item(label, cb, data, pop);
    gtk_widget_add_css_class(b, "tool-btn");
    gtk_label_set_xalign(GTK_LABEL(gtk_button_get_child(GTK_BUTTON(b))), 0.5);
    gtk_box_append(GTK_BOX(col), b);
    return b;
}

static void tool_flag(GtkWidget *col, const char *label, const char *flag,
                      gpointer data, GtkWidget *pop) {
    GtkWidget *b = tool_button(col, label, G_CALLBACK(nqc_util_cb), data, pop);
    g_object_set_data(G_OBJECT(b), "nqc-flag", (gpointer) flag);
}

/* Grey outlines, magenta only on what is selected, blue Download and green
 * Run. Everything is scoped to .editor, so the Dashboard and the other
 * windows look as they did. The colors are the theme's, Omarchy's included. */
static void editor_css(GString *c, const char *bg, const char *bar,
                       const char *panel, const char *fg, const char *muted,
                       const char *green, const char *blue, const char *red) {
    g_string_append_printf(c,
        ".editor button, .editor menubutton > button, .editor dropdown > button,"
        ".editor .tab-chip, .editor .tool-title, .editor .settings-label {"
        "  font-family: \"" APP_FONT "\", sans-serif; }"
        ".editor button.round-btn, .editor button.browse-btn, .editor button.tool-btn,"
        ".editor button.plus-btn, .editor .home-btn, .editor menubutton.fab > button,"
        ".editor dropdown > button {"
        "  background: none; background-image: none; box-shadow: none; color: %s;"
        "  border: 2px solid alpha(%s, 0.55); border-radius: 999px; }"
        ".editor button:hover, .editor menubutton > button:hover, .editor dropdown > button:hover {"
        "  background-color: alpha(%s, 0.18); }"
        ".editor button:disabled { opacity: 0.45; }",
        fg, muted, muted);

    g_string_append_printf(c,
        /* top bar */
        "box.topbar.editor { background-color: %s; }"
        ".editor button.home-btn { min-width: 38px; min-height: 38px; padding: 0; }"
        ".editor button.plus-btn { min-width: 34px; min-height: 34px; }"
        ".editor .tab-chip { background: none; border: 2px solid alpha(%s, 0.55); }"
        ".editor .tab-chip.tab-idle { border-color: alpha(currentColor, 0.2); }"
        ".editor button.tab-select, .editor button.tab-x { background: none;"
        "  background-image: none; box-shadow: none; border: none; padding: 0; }"
        ".editor button.tab-x { min-width: 24px; min-height: 24px; border-radius: 999px; }"
        ".editor button.tab-select label { text-transform: none; }"
        ".editor .tab-chip menubutton.kebab-btn > button { min-width: 18px; padding: 0 2px; }"
        ".editor .seg { background: none; }"
        ".editor .seg button { border: 2px solid transparent; font-size: 11px; color: %s;"
        "  text-transform: uppercase; }"
        ".editor .seg button:checked, .editor .seg button.on {"
        "  background: none; box-shadow: none; color: %s; border-color: #C10085; }"
        /* the editor fills the screen */
        ".editor .panel { margin: 0; border-radius: 0; }",
        bar, muted, muted, fg);

    g_string_append_printf(c,
        /* round buttons over the editor */
        ".editor menubutton.fab > button { background-color: %s; min-width: 44px;"
        "  min-height: 44px; padding: 0; }"
        ".editor menubutton.fab > button:checked { border-color: #C10085; }"
        /* console */
        ".editor .console-head { background-color: %s; padding: 6px 14px;"
        "  border-top: 2px solid alpha(%s, 0.35); }"
        ".editor button.console-tab { min-width: 46px; min-height: 26px; padding: 2px 10px; }"
        /* bottom bar */
        ".editor .bottom-bar { background-color: %s; padding: 12px 18px;"
        "  border-top: 1px solid alpha(%s, 0.35); }"
        ".editor .bottom-bar .seg { border: 2px solid alpha(%s, 0.55);"
        "  border-radius: 999px; padding: 3px; }"
        ".editor .bottom-bar button.round-btn { min-width: 48px; min-height: 48px; padding: 0; }"
        ".editor button.round-btn.dl { color: %s; border-color: %s; }"
        ".editor button.round-btn.go { color: %s; border-color: %s; }",
        panel, bar, muted, bar, muted, muted, blue, blue, green, green);

    g_string_append_printf(c,
        /* panels */
        ".editor popover.editor-pop > contents { background-color: %s; padding: 16px;"
        "  border: 2px solid alpha(%s, 0.55); border-radius: 20px; }"
        ".editor popover.editor-pop > arrow { background: none; border: none; }"
        ".editor button label { text-transform: uppercase; }"
        ".editor popover.snippet-pop button label { text-transform: none; }"
        ".editor dropdown button label, .editor dropdown popover label { text-transform: none; }"
        ".editor .settings-label { text-transform: uppercase; }"
        ".editor .command-row { background: none; border: none; padding: 0; }"
        ".editor menubutton.kebab-btn arrow { min-width: 0; min-height: 0; -gtk-icon-size: 0; }"
        ".editor .tool-title { font-size: 10px; color: %s; text-transform: uppercase; }"
        ".editor button.tool-btn { padding: 7px 14px; font-size: 11px;"
        "  text-transform: uppercase; }"
        ".editor button.browse-btn { font-size: 11px; }"
        ".editor entry { border-radius: 12px; }"
        "window { background-color: %s; }",
        panel, muted, muted, bg);

    /* tool windows: Remote, VLL, firmware, NXT Explorer and Screen */
    g_string_append_printf(c,
        "box.editor.drawer { background-color: %s; border: none; }"
        ".editor .card-title, .editor .fw-title { font-family: \"" APP_FONT "\", sans-serif; }"
        ".editor button.qa-btn, .editor button.pill-btn, .editor button.close-btn {"
        "  background: none; background-image: none; box-shadow: none; color: %s;"
        "  border: 2px solid alpha(%s, 0.55); border-radius: 999px;"
        "  padding: 8px 16px; font-size: 11px; }"
        ".editor button.close-btn { padding: 4px 12px; }"
        ".editor button.qa-btn:hover, .editor button.pill-btn:hover,"
        ".editor button.close-btn:hover { background-color: alpha(%s, 0.18); }"
        ".editor button.qa-btn:active, .editor button.pill-btn:active,"
        ".editor checkbutton.fw-opt:checked { border-color: #C10085; }"
        ".editor button.qa-btn.qa-green { color: %s; border-color: %s; }"
        ".editor button.qa-btn.dl, .editor button.pill-btn.pill-blue { color: %s; border-color: %s; }"
        ".editor button.qa-btn.danger { color: %s; border-color: %s; }",
        bg, fg, muted, muted, green, green, blue, blue, red, red);
}
