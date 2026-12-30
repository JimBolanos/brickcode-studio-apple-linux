/* Watch for the NXT (over its USB cable) and the RCX (through the tower):
 * what is on each port, live, with the ports where they are on the brick.
 * Neither brick can tell which sensor is plugged in, so each sensor card has
 * a list to say it; "as it is" reads with whatever is set on the brick. */

typedef enum { WATCH_NXT, WATCH_RCX } WatchKind;
typedef enum { WI_NONE, WI_DIAL, WI_BAR, WI_RING, WI_SWATCH } WatchIcon;

typedef struct {
    WatchIcon icon;
    double level;              /* degrees, 0..1, on or off, or colour number */
    char value[24], detail[48];
} WatchReading;

/* "as it is" first; the rest is what Watch can set a port to */
typedef struct { const char *name; guint8 type, mode; } WatchSensor;
static const WatchSensor WATCH_NXT_SENSORS[] = {
    { "as it is", 0, 0 }, { "Touch", 0x01, 0x20 }, { "Light, lamp on", 0x05, 0x80 },
    { "Light, lamp off", 0x06, 0x80 }, { "Sound", 0x07, 0x80 }, { "Ultrasonic", 0x0B, 0x00 },
    { "Color (NXT 2.0)", 0x0D, 0x00 }, { NULL, 0, 0 } };
static const WatchSensor WATCH_RCX_SENSORS[] = {
    { "as it is", 0, 0 }, { "Touch", 1, 0x20 }, { "Light sensor", 3, 0x80 }, { "Rotation", 4, 0xE0 },
    { "Temperature", 2, 0xA0 }, { "Raw value", 0, 0x00 }, { NULL, 0, 0 } };

/* ---- what the bricks answer ---- */

static void watch_set(WatchReading *r, WatchIcon icon, double level,
                      const char *value, const char *detail) {
    r->icon = icon;
    r->level = level;
    g_strlcpy(r->value, value, sizeof(r->value));
    g_strlcpy(r->detail, detail, sizeof(r->detail));
}

static void watch_touch(WatchReading *r, gboolean down) {
    watch_set(r, WI_RING, down, T(down ? "Pressed" : "Released"), T("Touch"));
}

/* GetInputValues reply; cm is the ultrasonic reading, -1 before there is one */
static void watch_nxt_input(const guint8 *rep, int cm, WatchReading *r) {
    int type = rep[6];
    int raw = rep[8] | (rep[9] << 8);
    int scaled = (gint16)(rep[12] | (rep[13] << 8));
    char v[24];
    if (type == 0x00) {
        watch_set(r, WI_NONE, 0, "\u2014", T("choose the sensor"));
    } else if (type == 0x01) {
        watch_touch(r, raw < 512);
    } else if (type >= 0x05 && type <= 0x08) {
        snprintf(v, sizeof(v), "%d %%", scaled);
        watch_set(r, WI_BAR, scaled / 100.0, v, T(type <= 0x06 ? "light" : "sound"));
    } else if (type == 0x0A || type == 0x0B) {
        if (cm < 0 || cm >= 255)
            watch_set(r, WI_BAR, 0, "\u2014", T(cm < 0 ? "distance" : "nothing in range"));
        else {
            snprintf(v, sizeof(v), "%d cm", cm);
            watch_set(r, WI_BAR, cm / 250.0, v, T("distance"));
        }
    } else if (type == 0x0D && scaled >= 1 && scaled <= 6) {
        static const char *const names[] = { "Black", "Blue", "Green", "Yellow", "Red", "White" };
        watch_set(r, WI_SWATCH, scaled, T(names[scaled - 1]), T("colour"));
    } else {
        snprintf(v, sizeof(v), "%d", scaled);
        watch_set(r, WI_NONE, 0, v, T("raw"));
    }
}

/* GetOutputState reply: the rotation count, and the power while it turns */
static void watch_nxt_motor(const guint8 *rep, WatchReading *r) {
    int power = (gint8)rep[4], state = rep[8];
    gint32 turns = (gint32)((guint32)rep[21] | ((guint32)rep[22] << 8) |
                            ((guint32)rep[23] << 16) | ((guint32)rep[24] << 24));
    char v[24], d[48];
    snprintf(v, sizeof(v), "%d\u00b0", turns);
    if (state && power) snprintf(d, sizeof(d), "%s %d", T("power"), power);
    else g_strlcpy(d, T("stopped"), sizeof(d));
    watch_set(r, WI_DIAL, turns, v, d);
}

static void watch_rcx_input(int type, int value, WatchReading *r) {
    char v[24];
    snprintf(v, sizeof(v), "%d", value);
    if (type == 1) {
        watch_touch(r, value == 0 || value == 1 ? value : value < 512);
    } else if (type == 2) {                    /* tenths of a degree */
        snprintf(v, sizeof(v), "%.1f\u00b0", value / 10.0);
        watch_set(r, WI_NONE, 0, v, T("Temperature"));
    } else if (type == 3 && value >= 0 && value <= 100) {
        snprintf(v, sizeof(v), "%d %%", value);
        watch_set(r, WI_BAR, value / 100.0, v, T("light"));
    } else if (type == 4) {
        watch_set(r, WI_DIAL, value * 22.5, v, T("rotation, 16 per turn"));
    } else {
        watch_set(r, WI_NONE, 0, v, T(type ? "raw" : "choose the sensor"));
    }
}

/* output status: two bits of on / off / float, one of direction, three of power */
static void watch_rcx_motor(int status, WatchReading *r) {
    int mode = (status >> 6) & 3;
    char d[48];
    if (mode >= 2) {
        snprintf(d, sizeof(d), "%s \u00b7 %s %d", T(status & 8 ? "forward" : "reverse"),
                 T("power"), status & 7);
        watch_set(r, WI_RING, 1, T("On"), d);
    } else {
        watch_set(r, WI_RING, 0, T(mode ? "Off" : "Float"), T(mode ? "brake" : "free"));
    }
}

/* nqc -raw prints each answer as a line of two bytes, low one first */
static gboolean watch_rcx_numbers(const char *out, int *v, int n) {
    char **lines = g_strsplit(out ? out : "", "\n", -1);
    int got = 0;
    gboolean ok = TRUE;
    for (int i = 0; ok && lines[i]; i++) {
        unsigned lo, hi;
        if (!*g_strstrip(lines[i])) continue;
        ok = got < n && sscanf(lines[i], "%2x %2x", &lo, &hi) == 2;
        if (ok) v[got++] = (gint16)(lo | (hi << 8));
    }
    g_strfreev(lines);
    return ok && got == n;
}

#define WATCH_RCX_QUERIES 10   /* value and type x3, motors x3, battery */

static void watch_raw(GPtrArray *argv, const char *format, int a, int b) {
    g_ptr_array_add(argv, g_strdup("-raw"));
    g_ptr_array_add(argv, g_strdup_printf(format, a, b));
}

/* The nqc arguments for one round: first any sensor just chosen (and it is
 * no longer pending), then the queries. */
static void watch_rcx_args(GPtrArray *argv, int *pending) {
    for (int p = 0; p < 3; p++) {
        if (pending[p] <= 0) continue;
        watch_raw(argv, "32%02x%02x", p, WATCH_RCX_SENSORS[pending[p]].type);
        watch_raw(argv, "42%02x%02x", p, WATCH_RCX_SENSORS[pending[p]].mode);
        pending[p] = -1;
    }
    for (int p = 0; p < 3; p++) {
        watch_raw(argv, "1209%02x", p, 0);
        watch_raw(argv, "120a%02x", p, 0);
    }
    for (int p = 0; p < 3; p++) watch_raw(argv, "1203%02x", p, 0);
    g_ptr_array_add(argv, g_strdup("-raw"));
    g_ptr_array_add(argv, g_strdup("30"));
}

/* ---- the window ---- */

#define WATCH_CARDS 7
#define WATCH_GAP 12

typedef struct {
    const char *port;
    double x;                  /* where the port is along the brick, 0 to 1 */
    GtkWidget *box, *icon, *value, *detail;
    WatchReading r;
} WatchCard;

typedef struct {
    AppState *st;
    WatchKind kind;
    GtkWidget *window, *status, *stop, *footer;
    WatchCard card[WATCH_CARDS];
    int n_top, n_cards, first_sensor, n_sensors;
    int pending[4];            /* a sensor just chosen from a list, or -1 */
    gboolean set_up[4];        /* NXT ports to let go of on closing */
    gboolean stop_wanted, closed;
    libusb_context *usb;
    libusb_device_handle *h;
    GSubprocess *proc;
    guint timer, watchdog;
} Watch;

static void watch_close_usb(libusb_device_handle *h) {
    libusb_release_interface(h, 0);
    libusb_close(h);
}

/* the test puts a stand-in NXT behind these */
static gboolean (*watch_io)(libusb_device_handle *, const guint8 *, int,
                            guint8 *, int) = nxt_transact;
static libusb_device_handle *(*watch_usb_open)(libusb_context *) = nxt_usb_open;
static void (*watch_usb_close)(libusb_device_handle *) = watch_close_usb;

static void watch_status(Watch *w, const char *text, gboolean can_stop) {
    gtk_label_set_text(GTK_LABEL(w->status), T(text));
    gtk_widget_set_visible(w->stop, can_stop);
}

static void watch_show(WatchCard *c, const WatchReading *r) {
    c->r = *r;
    gtk_label_set_text(GTK_LABEL(c->value), r->value);
    gtk_label_set_text(GTK_LABEL(c->detail), r->detail);
    gtk_widget_set_visible(c->icon, r->icon != WI_NONE);
    gtk_widget_queue_draw(c->icon);
}

static void watch_battery(Watch *w, int mv) {
    char b[40];
    snprintf(b, sizeof(b), T("Battery %.1f V"), mv / 1000.0);
    gtk_label_set_text(GTK_LABEL(w->footer), b);
}

/* one round of questions to the NXT; FALSE if it stopped answering */
static gboolean watch_nxt_read(Watch *w) {
    guint8 q[8] = { CMD_DIRECT_REPLY }, rep[32];
    WatchReading r;
    if (w->stop_wanted) {
        q[1] = DIRECT_STOP_PROGRAM;
        if (!watch_io(w->h, q, 2, rep, sizeof(rep))) return FALSE;
        w->stop_wanted = FALSE;
    }
    q[1] = 0x11;                               /* the name of the running program */
    if (!watch_io(w->h, q, 2, rep, sizeof(rep))) return FALSE;
    if (rep[2] == 0) {
        watch_status(w, "A program is running on the NXT. Stop it to watch the ports.", TRUE);
        return TRUE;
    }
    watch_status(w, "\u25cf live", FALSE);
    q[1] = DIRECT_GET_BATTERY_LEVEL;
    if (!watch_io(w->h, q, 2, rep, sizeof(rep))) return FALSE;
    watch_battery(w, rep[3] | (rep[4] << 8));
    for (int p = 0; p < 3; p++) {
        q[1] = 0x06; q[2] = p;                 /* GetOutputState */
        if (!watch_io(w->h, q, 3, rep, sizeof(rep))) return FALSE;
        if (rep[2]) continue;
        watch_nxt_motor(rep, &r);
        watch_show(&w->card[p], &r);
    }
    for (int p = 0; p < 4; p++) {
        if (w->pending[p] > 0) {
            q[1] = 0x05; q[2] = p;             /* SetInputMode */
            q[3] = WATCH_NXT_SENSORS[w->pending[p]].type;
            q[4] = WATCH_NXT_SENSORS[w->pending[p]].mode;
            if (!watch_io(w->h, q, 5, rep, sizeof(rep))) return FALSE;
            w->set_up[p] = TRUE;
            w->pending[p] = -1;
        }
        q[1] = 0x07; q[2] = p;                 /* GetInputValues */
        if (!watch_io(w->h, q, 3, rep, sizeof(rep))) return FALSE;
        if (rep[2]) continue;
        guint8 in[32];
        memcpy(in, rep, sizeof(in));
        int cm = -1;
        if (in[6] == 0x0A || in[6] == 0x0B) {
            /* the ultrasonic is on I2C: read the last answer, ask again */
            q[1] = 0x10; q[2] = p;             /* LSRead */
            if (!watch_io(w->h, q, 3, rep, sizeof(rep))) return FALSE;
            if (!rep[2] && rep[3] >= 1) cm = rep[4];
            guint8 ask[7] = { CMD_DIRECT_REPLY, 0x0F, p, 2, 1, 0x02, 0x42 };
            if (!watch_io(w->h, ask, sizeof(ask), rep, sizeof(rep))) return FALSE;
            if (cm < 0 && w->card[3 + p].r.icon == WI_BAR) continue;  /* keep the last one */
        }
        watch_nxt_input(in, cm, &r);
        watch_show(&w->card[3 + p], &r);
    }
    return TRUE;
}

static gboolean watch_nxt_tick(gpointer data) {
    Watch *w = data;
    if (!w->h) w->h = watch_usb_open(w->usb);
    if (w->h && watch_nxt_read(w)) return G_SOURCE_CONTINUE;
    if (w->h) { watch_usb_close(w->h); w->h = NULL; }
    watch_status(w, "NXT not found. Check the USB cable and that it is on.", FALSE);
    return G_SOURCE_CONTINUE;
}

static void watch_free(Watch *w) {
    if (w->proc) g_object_unref(w->proc);
    g_free(w);
}

static void watch_rcx_start(Watch *w);

static gboolean watch_rcx_next(gpointer data) {
    Watch *w = data;
    w->timer = 0;
    watch_rcx_start(w);
    return G_SOURCE_REMOVE;
}

static gboolean watch_rcx_late(gpointer data) {
    Watch *w = data;
    w->watchdog = 0;
    if (w->proc) g_subprocess_force_exit(w->proc);
    return G_SOURCE_REMOVE;
}

static void watch_rcx_done(GObject *source, GAsyncResult *res, gpointer data) {
    Watch *w = data;
    char *out = NULL, *err = NULL;
    int v[WATCH_RCX_QUERIES];
    gboolean ok = g_subprocess_communicate_utf8_finish(w->proc, res, &out, &err, NULL) &&
                  g_subprocess_get_successful(w->proc) &&
                  watch_rcx_numbers(out, v, WATCH_RCX_QUERIES);
    g_free(out);
    g_free(err);
    g_clear_object(&w->proc);
    if (w->watchdog) { g_source_remove(w->watchdog); w->watchdog = 0; }
    if (w->closed) { watch_free(w); return; }
    if (ok) {
        WatchReading r;
        watch_status(w, "\u25cf live", FALSE);
        for (int p = 0; p < 3; p++) {
            watch_rcx_input(v[2 * p + 1], v[2 * p], &r);
            watch_show(&w->card[p], &r);
            watch_rcx_motor(v[6 + p] & 0xFF, &r);
            watch_show(&w->card[3 + p], &r);
        }
        watch_battery(w, v[9]);
    } else {
        watch_status(w, "The RCX does not answer. Turn it on and point it at the tower.", FALSE);
    }
    w->timer = g_timeout_add(ok ? 100 : 700, watch_rcx_next, w);
}

static void watch_rcx_start(Watch *w) {
    AppState *st = w->st;
    guint t = gtk_drop_down_get_selected(GTK_DROP_DOWN(st->target_dropdown));
    GPtrArray *argv = g_ptr_array_new_with_free_func(g_free);
    g_ptr_array_add(argv, g_strdup(NQC_CMD));
    g_ptr_array_add(argv, g_strdup_printf("-T%s", NQC_TARGETS[t].name));
    watch_rcx_args(argv, w->pending);
    g_ptr_array_add(argv, NULL);

    GSubprocessLauncher *l = g_subprocess_launcher_new(
        G_SUBPROCESS_FLAGS_STDOUT_PIPE | G_SUBPROCESS_FLAGS_STDERR_PIPE);
    char *port = g_strstrip(g_strdup(gtk_editable_get_text(GTK_EDITABLE(st->tower_entry))));
    if (*port) g_subprocess_launcher_setenv(l, "RCX_PORT", port, TRUE);
    g_free(port);
    w->proc = g_subprocess_launcher_spawnv(l, (const char *const *)argv->pdata, NULL);
    g_object_unref(l);
    g_ptr_array_free(argv, TRUE);
    if (!w->proc) {
        watch_status(w, "nqc could not be started.", FALSE);
        return;
    }
    w->watchdog = g_timeout_add_seconds(20, watch_rcx_late, w);
    g_subprocess_communicate_utf8_async(w->proc, NULL, NULL, watch_rcx_done, w);
}

static void watch_destroyed(GtkWidget *window, gpointer data) {
    Watch *w = data;
    w->closed = TRUE;
    if (w->timer) g_source_remove(w->timer);
    if (w->h) {                                /* lamps off: let our sensors go */
        for (int p = 0; p < 4; p++) {
            guint8 q[5] = { CMD_DIRECT_REPLY, 0x05, p, 0, 0 }, rep[8];
            if (w->set_up[p]) watch_io(w->h, q, sizeof(q), rep, sizeof(rep));
        }
        watch_usb_close(w->h);
    }
    if (w->usb) libusb_exit(w->usb);
    if (w->proc) g_subprocess_force_exit(w->proc);   /* watch_rcx_done frees */
    else watch_free(w);
}

/* dial, bar, ring or colour, in the card's little square */
static void watch_icon_draw(GtkDrawingArea *area, cairo_t *cr, int width, int height,
                            gpointer data) {
    const WatchReading *r = &((WatchCard *)data)->r;
    double cx = width / 2.0, cy = height / 2.0, k = MIN(width, height) / 2.0 - 3;
    if (r->icon == WI_DIAL) {
        double a = fmod(r->level, 360) * G_PI / 180;
        cairo_set_line_width(cr, 4);
        cairo_set_source_rgb(cr, .42, .42, .46);
        cairo_arc(cr, cx, cy, k, 0, 2 * G_PI);
        cairo_stroke(cr);
        cairo_set_source_rgb(cr, .25, .84, .78);
        cairo_set_line_cap(cr, CAIRO_LINE_CAP_ROUND);
        cairo_move_to(cr, cx, cy);
        cairo_line_to(cr, cx + sin(a) * (k - 3), cy - cos(a) * (k - 3));
        cairo_stroke(cr);
    } else if (r->icon == WI_BAR) {
        double f = CLAMP(r->level, 0, 1) * (height - 2);
        cairo_set_source_rgba(cr, .5, .5, .5, .25);
        cairo_rectangle(cr, cx - 7, 1, 14, height - 2);
        cairo_fill(cr);
        cairo_set_source_rgb(cr, .25, .84, .78);
        cairo_rectangle(cr, cx - 7, height - 1 - f, 14, f);
        cairo_fill(cr);
    } else if (r->icon == WI_RING) {
        cairo_set_line_width(cr, 4);
        cairo_set_source_rgb(cr, .25, .84, .78);
        cairo_arc(cr, cx, cy, k, 0, 2 * G_PI);
        if (r->level) cairo_fill(cr); else cairo_stroke(cr);
    } else if (r->icon == WI_SWATCH) {
        static const double rgb[][3] = { {0, 0, 0}, {.11, .44, .88}, {.13, .65, .35},
            {.96, .78, 0}, {.88, .2, .18}, {1, 1, 1} };
        const double *c = rgb[CLAMP((int)r->level, 1, 6) - 1];
        cairo_arc(cr, cx, cy, k, 0, 2 * G_PI);
        cairo_set_source_rgb(cr, c[0], c[1], c[2]);
        cairo_fill_preserve(cr);
        cairo_set_source_rgba(cr, .5, .5, .5, .8);
        cairo_set_line_width(cr, 1);
        cairo_stroke(cr);
    }
}

/* the brick in the middle, and a dashed line from every card to its port */
static void watch_art_draw(GtkDrawingArea *area, cairo_t *cr, int width, int height,
                           gpointer data) {
    Watch *w = data;
    void (*brick)(cairo_t *, int, int) = w->kind == WATCH_NXT ? bk_draw_nxt : bk_draw_rcx;
    cairo_surface_t *ink = cairo_recording_surface_create(CAIRO_CONTENT_COLOR_ALPHA, NULL);
    cairo_t *rc = cairo_create(ink);
    brick(rc, 600, 600);
    cairo_destroy(rc);
    double x, y, bw, bh, gap = 36;
    cairo_recording_surface_ink_extents(ink, &x, &y, &bw, &bh);
    double s = (height - 2 * gap) / bh;
    double left = (width - bw * s) / 2;
    cairo_save(cr);
    cairo_translate(cr, left - x * s, gap - y * s);
    cairo_scale(cr, s, s);
    cairo_set_source_surface(cr, ink, 0, 0);
    cairo_paint(cr);
    cairo_restore(cr);
    cairo_surface_destroy(ink);

    const double dash[] = { 5, 5 };
    cairo_set_source_rgba(cr, .55, .55, .58, 1);
    cairo_set_line_width(cr, 1.5);
    cairo_set_dash(cr, dash, 2, 0);
    for (int i = 0; i < w->n_cards; i++) {
        gboolean top = i < w->n_top;
        int n = top ? w->n_top : w->n_cards - w->n_top, col = top ? i : i - w->n_top;
        double cw = (width - WATCH_GAP * (n - 1)) / (double)n;
        double from = col * (cw + WATCH_GAP) + cw / 2, to = left + w->card[i].x * bw * s;
        double y0 = top ? 0 : height, y1 = top ? gap : height - gap;
        /* the outer ports bend near the brick, so that no two lines cross */
        double bend = y0 + (y1 - y0) * (col == 0 || col == n - 1 ? 2 : 1) / 3.0;
        cairo_move_to(cr, from, y0);
        cairo_line_to(cr, from, bend);
        cairo_line_to(cr, to, bend);
        cairo_line_to(cr, to, y1);
        cairo_stroke(cr);
    }
}

static void watch_chosen(GObject *list, GParamSpec *spec, gpointer data) {
    Watch *w = data;
    int p = GPOINTER_TO_INT(g_object_get_data(list, "port"));
    w->pending[p] = gtk_drop_down_get_selected(GTK_DROP_DOWN(list));
}

static void watch_stop_cb(GtkButton *btn, gpointer data) {
    ((Watch *)data)->stop_wanted = TRUE;
}

static GtkWidget *watch_label(const char *text, const char *css, const char *name) {
    GtkWidget *l = gtk_label_new(text);
    gtk_label_set_xalign(GTK_LABEL(l), 0.0);
    if (css) gtk_widget_add_css_class(l, css);
    if (name) gtk_widget_set_name(l, name);
    return l;
}

static GtkWidget *watch_card(Watch *w, int i) {
    WatchCard *c = &w->card[i];
    int sensor = i - w->first_sensor;
    char name[24];
    c->box = gtk_box_new(GTK_ORIENTATION_HORIZONTAL, 8);
    gtk_widget_add_css_class(c->box, "watch-card");
    gtk_widget_set_size_request(c->box, 150, 92);
    gtk_box_append(GTK_BOX(c->box), watch_label(c->port, "watch-port", NULL));
    c->icon = gtk_drawing_area_new();
    gtk_widget_set_size_request(c->icon, 36, 40);
    gtk_widget_set_valign(c->icon, GTK_ALIGN_CENTER);
    gtk_widget_set_visible(c->icon, FALSE);
    gtk_drawing_area_set_draw_func(GTK_DRAWING_AREA(c->icon), watch_icon_draw, c, NULL);
    gtk_box_append(GTK_BOX(c->box), c->icon);

    GtkWidget *col = gtk_box_new(GTK_ORIENTATION_VERTICAL, 2);
    gtk_widget_set_valign(col, GTK_ALIGN_CENTER);
    if (sensor >= 0 && sensor < w->n_sensors) {
        const WatchSensor *s = w->kind == WATCH_NXT ? WATCH_NXT_SENSORS : WATCH_RCX_SENSORS;
        GtkStringList *items = gtk_string_list_new(NULL);
        for (; s->name; s++) gtk_string_list_append(items, T(s->name));
        GtkWidget *list = gtk_drop_down_new(G_LIST_MODEL(items), NULL);
        snprintf(name, sizeof(name), "watch-type-%s", c->port);
        gtk_widget_set_name(list, name);
        g_object_set_data(G_OBJECT(list), "port", GINT_TO_POINTER(sensor));
        g_signal_connect(list, "notify::selected", G_CALLBACK(watch_chosen), w);
        gtk_box_append(GTK_BOX(col), list);
    } else {
        gtk_box_append(GTK_BOX(col), watch_label("Motor", "watch-small", NULL));
    }
    snprintf(name, sizeof(name), "watch-value-%s", c->port);
    c->value = watch_label("\u2014", "watch-value", name);
    c->detail = watch_label("", "watch-small", NULL);
    gtk_box_append(GTK_BOX(col), c->value);
    gtk_box_append(GTK_BOX(col), c->detail);
    gtk_box_append(GTK_BOX(c->box), col);
    return c->box;
}

static void open_watch(AppState *st, WatchKind kind) {
    static const char *const nxt[] = { "A", "B", "C", "1", "2", "3", "4" };
    static const double nxt_x[] = { .21, .41, .60, .18, .39, .61, .82 };
    static const char *const rcx[] = { "1", "2", "3", "A", "B", "C" };
    static const double rcx_x[] = { .26, .50, .74, .26, .50, .74 };

    Watch *w = g_new0(Watch, 1);
    w->st = st;
    w->kind = kind;
    w->n_top = 3;
    w->n_cards = kind == WATCH_NXT ? 7 : 6;
    w->first_sensor = kind == WATCH_NXT ? 3 : 0;
    w->n_sensors = kind == WATCH_NXT ? 4 : 3;
    for (int p = 0; p < 4; p++) w->pending[p] = -1;

    w->window = gtk_window_new();
    gtk_widget_set_name(w->window, "watch");
    const char *title = kind == WATCH_NXT ? "Watch \u00b7 NXT" : "Watch \u00b7 RCX";
    gtk_window_set_title(GTK_WINDOW(w->window), title);
    gtk_window_set_transient_for(GTK_WINDOW(w->window), GTK_WINDOW(st->window));
    gtk_window_set_modal(GTK_WINDOW(w->window), TRUE);  /* the tower is ours */

    GtkWidget *vbox = gtk_box_new(GTK_ORIENTATION_VERTICAL, 4);
    gtk_widget_add_css_class(vbox, "editor");
    gtk_widget_add_css_class(vbox, "watch-body");
    gtk_window_set_child(GTK_WINDOW(w->window), vbox);

    GtkWidget *head = gtk_box_new(GTK_ORIENTATION_HORIZONTAL, 10);
    gtk_box_append(GTK_BOX(head), watch_label(title, "watch-title", NULL));
    w->status = watch_label(T("reading\u2026"), "watch-small", "watch-status");
    gtk_label_set_wrap(GTK_LABEL(w->status), TRUE);
    gtk_label_set_max_width_chars(GTK_LABEL(w->status), 40);
    gtk_widget_set_hexpand(w->status, TRUE);
    gtk_widget_set_halign(w->status, GTK_ALIGN_END);
    gtk_box_append(GTK_BOX(head), w->status);
    w->stop = gtk_button_new_with_label(T("Stop it and watch"));
    gtk_widget_set_name(w->stop, "watch-stop");
    gtk_widget_set_visible(w->stop, FALSE);
    g_signal_connect(w->stop, "clicked", G_CALLBACK(watch_stop_cb), w);
    gtk_box_append(GTK_BOX(head), w->stop);
    gtk_box_append(GTK_BOX(vbox), head);

    GtkWidget *top = gtk_box_new(GTK_ORIENTATION_HORIZONTAL, WATCH_GAP);
    GtkWidget *bottom = gtk_box_new(GTK_ORIENTATION_HORIZONTAL, WATCH_GAP);
    gtk_box_set_homogeneous(GTK_BOX(top), TRUE);
    gtk_box_set_homogeneous(GTK_BOX(bottom), TRUE);
    for (int i = 0; i < w->n_cards; i++) {
        w->card[i].port = kind == WATCH_NXT ? nxt[i] : rcx[i];
        w->card[i].x = kind == WATCH_NXT ? nxt_x[i] : rcx_x[i];
        gtk_box_append(GTK_BOX(i < w->n_top ? top : bottom), watch_card(w, i));
    }
    GtkWidget *art = gtk_drawing_area_new();
    gtk_drawing_area_set_content_height(GTK_DRAWING_AREA(art), 340);
    gtk_drawing_area_set_draw_func(GTK_DRAWING_AREA(art), watch_art_draw, w, NULL);
    gtk_widget_set_vexpand(art, TRUE);
    gtk_box_append(GTK_BOX(vbox), top);
    gtk_box_append(GTK_BOX(vbox), art);
    gtk_box_append(GTK_BOX(vbox), bottom);
    w->footer = watch_label("", "watch-small", NULL);
    gtk_label_set_xalign(GTK_LABEL(w->footer), 0.5);
    gtk_box_append(GTK_BOX(vbox), w->footer);

    g_signal_connect(w->window, "destroy", G_CALLBACK(watch_destroyed), w);
    gtk_window_present(GTK_WINDOW(w->window));
    if (kind == WATCH_NXT) {
        libusb_init(&w->usb);
        w->timer = g_timeout_add(150, watch_nxt_tick, w);
    } else {
        watch_rcx_start(w);
    }
}

static void open_watch_nxt_cb(GtkButton *btn, gpointer user_data) {
    open_watch(user_data, WATCH_NXT);
}

static void open_watch_rcx_cb(GtkButton *btn, gpointer user_data) {
    AppState *st = user_data;
    guint t = gtk_drop_down_get_selected(GTK_DROP_DOWN(st->target_dropdown));
    if (st->running)
        log_output(st, "Wait for the current command to finish.", "err");
    else if (t > 1)
        log_output(st, "Watch reads the RCX. It does not read the Scout or the Spybot yet.", "err");
    else
        open_watch(st, WATCH_RCX);
}
