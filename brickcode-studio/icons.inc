/* The code screen's icons, drawn here so they look the same on every system:
 * not every Mac has an icon theme. They take the button's text color. */

typedef enum { IC_HOME, IC_BRICK, IC_TOOLS, IC_GEAR, IC_CONSOLE,
               IC_DOWNLOAD, IC_STOP, IC_PLAY } IconKind;

static void icon_draw(GtkDrawingArea *area, cairo_t *cr, int w, int h, gpointer data) {
    GdkRGBA c;
    gtk_widget_get_color(GTK_WIDGET(area), &c);
    gdk_cairo_set_source_rgba(cr, &c);
    cairo_scale(cr, w / 24.0, h / 24.0);
    cairo_set_line_width(cr, 1.8);
    cairo_set_line_cap(cr, CAIRO_LINE_CAP_ROUND);
    cairo_set_line_join(cr, CAIRO_LINE_JOIN_ROUND);

    switch ((IconKind) GPOINTER_TO_INT(data)) {
    case IC_HOME:
        cairo_move_to(cr, 3, 11); cairo_line_to(cr, 12, 4); cairo_line_to(cr, 21, 11);
        cairo_move_to(cr, 5, 10); cairo_line_to(cr, 5, 20); cairo_line_to(cr, 10, 20);
        cairo_line_to(cr, 10, 14); cairo_line_to(cr, 14, 14); cairo_line_to(cr, 14, 20);
        cairo_line_to(cr, 19, 20); cairo_line_to(cr, 19, 10);
        break;
    case IC_BRICK:
        cairo_rectangle(cr, 6, 3, 12, 18);
        cairo_rectangle(cr, 9, 6, 6, 5);
        cairo_new_sub_path(cr); cairo_arc(cr, 12, 16, 1.6, 0, 2 * G_PI);
        break;
    case IC_TOOLS:                                   /* a spanner */
        cairo_new_sub_path(cr); cairo_arc(cr, 15.5, 8.5, 4.5, -0.1, 4.8);
        cairo_move_to(cr, 12.5, 11.5); cairo_line_to(cr, 5, 19);
        break;
    case IC_GEAR:
        cairo_new_sub_path(cr); cairo_arc(cr, 12, 12, 4, 0, 2 * G_PI);
        for (int i = 0; i < 8; i++) {
            double a = i * G_PI / 4;
            cairo_move_to(cr, 12 + 6.5 * cos(a), 12 + 6.5 * sin(a));
            cairo_line_to(cr, 12 + 9 * cos(a), 12 + 9 * sin(a));
        }
        break;
    case IC_CONSOLE:
        cairo_rectangle(cr, 3, 4, 18, 16);
        cairo_move_to(cr, 7, 9); cairo_line_to(cr, 10, 12); cairo_line_to(cr, 7, 15);
        cairo_move_to(cr, 12, 15); cairo_line_to(cr, 17, 15);
        break;
    case IC_DOWNLOAD:
        cairo_move_to(cr, 12, 4); cairo_line_to(cr, 12, 15);
        cairo_move_to(cr, 7, 11); cairo_line_to(cr, 12, 16); cairo_line_to(cr, 17, 11);
        cairo_move_to(cr, 5, 20); cairo_line_to(cr, 19, 20);
        break;
    case IC_STOP:
        cairo_rectangle(cr, 7, 7, 10, 10); cairo_fill(cr);
        return;
    case IC_PLAY:
        cairo_move_to(cr, 8, 5); cairo_line_to(cr, 19, 12); cairo_line_to(cr, 8, 19);
        cairo_close_path(cr); cairo_fill(cr);
        return;
    }
    cairo_stroke(cr);
}

static GtkWidget *icon_new(IconKind kind, int size) {
    GtkWidget *a = gtk_drawing_area_new();
    gtk_drawing_area_set_content_width(GTK_DRAWING_AREA(a), size);
    gtk_drawing_area_set_content_height(GTK_DRAWING_AREA(a), size);
    gtk_drawing_area_set_draw_func(GTK_DRAWING_AREA(a), icon_draw,
                                   GINT_TO_POINTER(kind), NULL);
    gtk_widget_set_halign(a, GTK_ALIGN_CENTER);
    gtk_widget_set_valign(a, GTK_ALIGN_CENTER);
    return a;
}
