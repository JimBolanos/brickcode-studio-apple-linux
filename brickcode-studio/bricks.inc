/* The four bricks, drawn with Cairo.
 *
 * Drawn from photographs of the real hardware, not from memory:
 *   RCX   - yellow, portrait. Grey input pads (1 2 3) above, black output
 *           pads (A B C) below, View / Prgm on the upper row and the red
 *           On-Off and green Run on the lower one.
 *   Scout - blue, portrait. Yellow stud pads 1 and 2, the light sensor
 *           barrel on top, Select / Change over the menu LCD, On-Off / Run
 *           under it, black A and B pads at the foot with the arrow keys
 *           between them.
 *   NXT   - white, portrait. Dark port strips top (A B C, USB) and bottom
 *           (1 2 3 4), the orange enter button between two grey arrows, the
 *           back button below it and the speaker grille on the right.
 *   EV3   - white and grey, portrait. The screen in a black window up in the
 *           grey bezel, four tabs on the LCD, then the cluster of buttons:
 *           up and down as one octagon, a pill either side and a square in
 *           the middle, lit red from underneath. Grey foot with the name.
 *           Drawn from a photograph for the proportions only; there is no
 *           logo on it, the LEGO one is not ours to draw.
 *   Robot Inventor - white, portrait, teal port housings along the sides.
 *           The four screw holes in the corners, a plain square where the
 *           logo sits (left blank, same reason) and the round Bluetooth
 *           button up top, the port letters A C E / B D F down the edges,
 *           the 5 x 5 light matrix in the middle (lit with a smile: it is
 *           invisible when off) and the round centre button between the
 *           left and right arrows at the foot.
 *   SPIKE Prime - the same hub with yellow port housings instead of teal.
 *   Technic Hub - light grey and nearly square: a raised middle panel with
 *           the light strip at the top and the green button, port marks
 *           D B on the left and C A on the right, a wider foot with a blank
 *           square where the logo is, and four dark grey mounting tabs with
 *           two pin holes each at the corners.
 *   BOOST Move Hub - white and long, drawn from above: a plate four studs
 *           wide down the whole length, with the green button and the light
 *           slit set into it a third of the way down, on a hub that is six
 *           studs wide at the top and the foot and narrower between them.
 *
 * Cairo rather than SVG on purpose: loading SVG into GTK4 would mean
 * librsvg as a new dependency on both Linux and macOS, and this program
 * carries none it does not need.
 */

static void bk_hex(cairo_t *cr, const char *hex) {
    unsigned int r = 0, g = 0, b = 0;
    sscanf(hex + (hex[0] == '#' ? 1 : 0), "%02x%02x%02x", &r, &g, &b);
    cairo_set_source_rgb(cr, r / 255.0, g / 255.0, b / 255.0);
}

static void bk_rrect(cairo_t *cr, double x, double y, double w, double h, double r) {
    cairo_new_path(cr);
    if (r > w / 2) r = w / 2;
    if (r > h / 2) r = h / 2;
    cairo_new_sub_path(cr);
    cairo_arc(cr, x + w - r, y + r,     r, -G_PI / 2, 0);
    cairo_arc(cr, x + w - r, y + h - r, r, 0,          G_PI / 2);
    cairo_arc(cr, x + r,     y + h - r, r, G_PI / 2,   G_PI);
    cairo_arc(cr, x + r,     y + r,     r, G_PI,       3 * G_PI / 2);
    cairo_close_path(cr);
}

static void bk_fill(cairo_t *cr, const char *hex,
                    double x, double y, double w, double h, double r) {
    bk_hex(cr, hex);
    bk_rrect(cr, x, y, w, h, r);
    cairo_fill(cr);
}

static void bk_dot(cairo_t *cr, const char *hex, double cx, double cy, double r) {
    bk_hex(cr, hex);
    cairo_new_path(cr);
    cairo_arc(cr, cx, cy, r, 0, 2 * G_PI);
    cairo_fill(cr);
}

/* Text anchored at the left, or centred when centre is TRUE. */
static void bk_text(cairo_t *cr, const char *hex, double x, double y,
                    double size, gboolean bold, gboolean centre, const char *s) {
    cairo_text_extents_t e;
    bk_hex(cr, hex);
    cairo_select_font_face(cr, "sans-serif", CAIRO_FONT_SLANT_NORMAL,
                           bold ? CAIRO_FONT_WEIGHT_BOLD : CAIRO_FONT_WEIGHT_NORMAL);
    cairo_set_font_size(cr, size);
    if (centre) {
        cairo_text_extents(cr, s, &e);
        x -= e.width / 2 + e.x_bearing;
    }
    cairo_move_to(cr, x, y);
    cairo_show_text(cr, s);
}

/* How much of the card a brick takes up. Below 1.0 it sits in its own
 * breathing room instead of touching the edges. */
#define BK_SCALE 0.80

/* Fit a design-space box of dw x dh into the widget, centred. */
static void bk_begin(cairo_t *cr, int w, int h, double dw, double dh) {
    double s = MIN(w / dw, h / dh) * BK_SCALE;
    cairo_translate(cr, (w - dw * s) / 2, (h - dh * s) / 2);
    cairo_scale(cr, s, s);
}

/* The four bricks are different shapes, so fitting each one to the card by
 * its own box made them different sizes: the EV3 (tall and narrow) came out
 * the biggest and the NXT the smallest. This scales each drawing so its
 * height is the same, BK_H design units, whatever the shape, and centres it.
 * x0..x1 and y0..y1 are what the drawing actually covers, measured, not the
 * round numbers it was laid out in. */
#define BK_H 266.0
static void bk_begin_n(cairo_t *cr, int w, int h,
                       double x0, double x1, double y0, double y1) {
    double s = MIN(w / 210.0, h / 272.0) * BK_SCALE * (BK_H / (y1 - y0));
    cairo_translate(cr, w / 2.0, h / 2.0);
    cairo_scale(cr, s, s);
    cairo_translate(cr, -(x0 + x1) / 2, -(y0 + y1) / 2);
}

/* The app's own icon, the same shapes as brickcode-studio.svg, drawn here
 * so the masthead needs neither librsvg nor an installed image file. */
static void bk_ellipse(cairo_t *cr, const char *hex,
                       double cx, double cy, double rx, double ry) {
    cairo_save(cr);
    cairo_new_path(cr);
    cairo_translate(cr, cx, cy);
    cairo_scale(cr, rx, ry);
    cairo_arc(cr, 0, 0, 1, 0, 2 * G_PI);
    cairo_restore(cr);
    bk_hex(cr, hex);
    cairo_fill(cr);
}

static void bk_draw_logo(cairo_t *cr, int w, int h) {
    cairo_save(cr);
    double s = MIN(w, h) / 512.0;
    cairo_translate(cr, (w - 512 * s) / 2, (h - 512 * s) / 2);
    cairo_scale(cr, s, s);

    cairo_pattern_t *g = cairo_pattern_create_linear(0, 0, 0, 512);
    cairo_pattern_add_color_stop_rgb(g, 0, 0x1C / 255.0, 0x2A / 255.0, 0x4A / 255.0);
    cairo_pattern_add_color_stop_rgb(g, 1, 0x12 / 255.0, 0x1A / 255.0, 0x30 / 255.0);
    bk_rrect(cr, 0, 0, 512, 512, 112.64);
    cairo_set_source(cr, g);
    cairo_fill(cr);
    cairo_pattern_destroy(g);

    bk_fill(cr, "#787E88", 66, 92, 380, 340, 44);
    bk_fill(cr, "#DEE2E8", 66, 84, 380, 336, 44);
    bk_fill(cr, "#F4F6FA", 80, 92, 352, 20, 10);
    bk_fill(cr, "#3C4048", 112, 128, 288, 138, 16);
    bk_fill(cr, "#96B08C", 122, 138, 268, 118, 10);

    bk_fill(cr, "#223422", 196, 170, 22, 22, 3);
    bk_fill(cr, "#223422", 296, 170, 22, 22, 3);
    bk_fill(cr, "#223422", 196, 214, 108, 12, 5);
    bk_fill(cr, "#223422", 184, 200, 16, 14, 5);
    bk_fill(cr, "#223422", 300, 200, 16, 14, 5);

    bk_fill(cr, "#464C58", 112, 292, 64, 48, 12);
    bk_fill(cr, "#464C58", 336, 292, 64, 48, 12);
    bk_fill(cr, "#464C58", 180, 362, 152, 30, 12);

    bk_ellipse(cr, "#FA8C14", 256, 316, 46, 34);
    bk_ellipse(cr, "#FFB046", 256, 310, 32, 18);

    bk_fill(cr, "#282C34", 112, 404, 52, 20, 6);
    bk_fill(cr, "#282C34", 176, 404, 52, 20, 6);
    bk_fill(cr, "#282C34", 240, 404, 52, 20, 6);
    bk_fill(cr, "#282C34", 304, 404, 52, 20, 6);

    cairo_restore(cr);
}

/* ------------------------------------------------------------------ RCX */
static void bk_draw_rcx(cairo_t *cr, int w, int h) {
    cairo_save(cr);
    bk_begin_n(cr, w, h, 6, 204, 1.9, 266);

    bk_fill(cr, "#C9A510", 6, 6, 198, 260, 13);      /* the edge below */
    bk_fill(cr, "#F4C81B", 6, 2, 198, 260, 13);      /* the yellow face */
    bk_fill(cr, "#1D1D1F", 74, 2, 62, 17, 4);        /* dark block on top */

    /* Three ports, not a grid. The brick has three inputs and three
     * outputs; the old drawing showed eight pads above and sixteen below,
     * which matched nothing on it and left the numbers labelling air. */
    bk_fill(cr, "#9A9A9A", 30, 26, 150, 46, 7);      /* inputs 1 2 3 */
    for (int port = 0; port < 3; port++)
        for (int row = 0; row < 2; row++)
            for (int col = 0; col < 2; col++)
                bk_fill(cr, "#C2C2C2", 34 + port * 54 + col * 18,
                        32 + row * 19, 16, 15, 2.5);

    bk_text(cr, "#1D1D1F", 27,  86, 11, TRUE, FALSE, "View");
    bk_text(cr, "#1D1D1F", 155, 86, 11, TRUE, FALSE, "Prgm");
    bk_text(cr, "#1D1D1F", 72,  87, 14, TRUE, TRUE,  "1");
    bk_text(cr, "#1D1D1F", 105, 87, 14, TRUE, TRUE,  "2");
    bk_text(cr, "#1D1D1F", 138, 87, 14, TRUE, TRUE,  "3");

    /* The screen. The old drawing left it out entirely, which is why the
     * middle read as a gap with the labels floating in it. */
    bk_fill(cr, "#7E8780", 60, 90, 90, 46, 10);
    bk_fill(cr, "#C5CCC0", 62, 92, 86, 42, 9);
    bk_dot(cr, "#3F4637", 105, 106, 3.1);            /* the running figure */
    bk_hex(cr, "#3F4637");
    cairo_set_line_width(cr, 2.6);
    cairo_set_line_cap(cr, CAIRO_LINE_CAP_ROUND);
    cairo_new_path(cr);
    cairo_move_to(cr, 105, 111); cairo_line_to(cr, 105, 120);
    cairo_move_to(cr, 105, 113); cairo_line_to(cr,  99, 117);
    cairo_move_to(cr, 105, 113); cairo_line_to(cr, 112, 115);
    cairo_move_to(cr, 105, 120); cairo_line_to(cr,  99, 126);
    cairo_move_to(cr, 105, 120); cairo_line_to(cr, 111, 125);
    cairo_stroke(cr);
    cairo_new_path(cr);

    /* a size smaller than the rest: at 11 it ran under the screen */
    bk_text(cr, "#1D1D1F", 22,  116, 10, TRUE, FALSE, "On-Off");
    bk_text(cr, "#1D1D1F", 160, 116, 11, TRUE, FALSE, "Run");
    bk_text(cr, "#1D1D1F", 72,  150, 14, TRUE, TRUE,  "A");
    bk_text(cr, "#1D1D1F", 105, 150, 14, TRUE, TRUE,  "B");
    bk_text(cr, "#1D1D1F", 138, 150, 14, TRUE, TRUE,  "C");

    bk_fill(cr, "#2B2B2D", 22,  90,  30, 15, 3);     /* View  */
    bk_fill(cr, "#2B2B2D", 158, 90,  30, 15, 3);     /* Prgm  */
    bk_fill(cr, "#D4302B", 22,  120, 30, 16, 3);     /* On-Off */
    bk_fill(cr, "#189A48", 158, 120, 30, 16, 3);     /* Run   */

    /* Outputs: three ports again, and the same height as the inputs. The
     * old one was nearly twice as tall; on the brick they match, and the
     * plain yellow that leaves below is on the real one too. */
    bk_fill(cr, "#4A4A4C", 30, 156, 150, 46, 7);     /* outputs A B C */
    for (int port = 0; port < 3; port++)
        for (int row = 0; row < 2; row++)
            for (int col = 0; col < 2; col++)
                bk_fill(cr, "#161618", 34 + port * 54 + col * 18,
                        162 + row * 19, 16, 15, 2.5);

    bk_text(cr, "#1D1D1F", 20, 252, 12, TRUE, FALSE, "RCX 2.0");
    cairo_save(cr);
    cairo_translate(cr, 190, 214);
    cairo_rotate(cr, G_PI / 2);
    bk_text(cr, "#1D1D1F", 0, 0, 11, TRUE, FALSE, "123456");
    cairo_restore(cr);

    cairo_restore(cr);
}

/* ---------------------------------------------------------------- Scout */
static void bk_draw_scout(cairo_t *cr, int w, int h) {
    cairo_save(cr);
    bk_begin_n(cr, w, h, 5.8, 208.2, 0, 286.2);

    bk_fill(cr, "#123A7A", 6, 10, 202, 276, 14);
    bk_fill(cr, "#1B50AE", 6, 6,  202, 276, 14);

    bk_fill(cr, "#17181A", 88, 0, 38, 34, 9);        /* light sensor barrel */
    bk_dot(cr, "#0E0F10", 107, 30, 13);
    bk_dot(cr, "#F2C81B", 34, 26, 6);                /* the little sun */
    bk_dot(cr, "#17181A", 52, 36, 4.5);
    bk_dot(cr, "#17181A", 68, 36, 4.5);
    bk_dot(cr, "#17181A", 146, 36, 4.5);
    bk_dot(cr, "#17181A", 162, 36, 4.5);

    /* the yellow stud pads, ports 1 and 2 */
    bk_fill(cr, "#E8C219", 26, 48, 56, 38, 5);
    bk_dot(cr, "#C9A510", 40, 60, 6);  bk_dot(cr, "#C9A510", 68, 60, 6);
    bk_dot(cr, "#C9A510", 40, 76, 6);  bk_dot(cr, "#C9A510", 68, 76, 6);
    bk_fill(cr, "#E8C219", 132, 48, 56, 38, 5);
    bk_dot(cr, "#C9A510", 146, 60, 6); bk_dot(cr, "#C9A510", 174, 60, 6);
    bk_dot(cr, "#C9A510", 146, 76, 6); bk_dot(cr, "#C9A510", 174, 76, 6);

    bk_text(cr, "#FFFFFF", 14,  70, 13, TRUE, FALSE, "1");
    bk_text(cr, "#FFFFFF", 194, 70, 13, TRUE, FALSE, "2");
    bk_text(cr, "#FFFFFF", 56,  99, 10, TRUE, FALSE, "Motion");
    bk_text(cr, "#FFFFFF", 98,  99, 10, TRUE, FALSE, "Touch");
    bk_text(cr, "#FFFFFF", 140, 99, 10, TRUE, FALSE, "Light");
    bk_text(cr, "#FFFFFF", 16,  116, 10, TRUE, FALSE, "Select");
    bk_text(cr, "#FFFFFF", 158, 116, 10, TRUE, FALSE, "Change");
    bk_text(cr, "#FFFFFF", 16,  152, 10, TRUE, FALSE, "On-Off");
    bk_text(cr, "#FFFFFF", 168, 152, 10, TRUE, FALSE, "Run");
    bk_text(cr, "#FFFFFF", 22,  196, 10, TRUE, FALSE, "Time");
    bk_text(cr, "#FFFFFF", 166, 196, 10, TRUE, FALSE, "FX");
    bk_text(cr, "#FFFFFF", 107, 198, 13, TRUE, TRUE,  "SCOUT");

    bk_fill(cr, "#232528", 16,  120, 34, 14, 3);
    bk_fill(cr, "#232528", 164, 120, 34, 14, 3);
    bk_fill(cr, "#D4302B", 16,  156, 34, 15, 3);
    bk_fill(cr, "#189A48", 164, 156, 34, 15, 3);

    bk_fill(cr, "#1E2023", 58, 104, 98, 78, 4);      /* the menu LCD */
    bk_fill(cr, "#A9C19B", 62, 108, 90, 70, 2);
    bk_text(cr, "#3E4C39", 65,  119, 6.5, FALSE, FALSE, "Forward");
    bk_text(cr, "#3E4C39", 92,  119, 6.5, FALSE, FALSE, "Reverse");
    bk_text(cr, "#3E4C39", 120, 119, 6.5, FALSE, FALSE, "Seek");
    bk_text(cr, "#3E4C39", 120, 130, 6.5, FALSE, FALSE, "Avoid");
    bk_text(cr, "#3E4C39", 120, 141, 6.5, FALSE, FALSE, "WaitFor");
    bk_text(cr, "#3E4C39", 120, 152, 6.5, FALSE, FALSE, "Brake");
    bk_hex(cr, "#3E4C39");
    cairo_set_line_width(cr, 1.4);
    cairo_new_path(cr);
    cairo_arc(cr, 72, 166, 4, 0, 2 * G_PI); cairo_stroke(cr);
    cairo_new_path(cr);
    cairo_arc(cr, 84, 166, 4, 0, 2 * G_PI); cairo_stroke(cr);

    /* output pads A and B */
    bk_fill(cr, "#17181A", 24, 206, 62, 54, 6);
    bk_dot(cr, "#3A3C40", 40, 222, 9);  bk_dot(cr, "#3A3C40", 70, 222, 9);
    bk_dot(cr, "#3A3C40", 40, 245, 9);  bk_dot(cr, "#3A3C40", 70, 245, 9);
    bk_fill(cr, "#17181A", 128, 206, 62, 54, 6);
    bk_dot(cr, "#3A3C40", 144, 222, 9); bk_dot(cr, "#3A3C40", 174, 222, 9);
    bk_dot(cr, "#3A3C40", 144, 245, 9); bk_dot(cr, "#3A3C40", 174, 245, 9);
    bk_text(cr, "#FFFFFF", 14,  214, 11, TRUE, FALSE, "A");
    bk_text(cr, "#FFFFFF", 196, 214, 11, TRUE, FALSE, "B");

    bk_hex(cr, "#9BA1A8");                           /* the arrow keys */
    const double up[2] = { 98, 118 };
    for (int i = 0; i < 2; i++) {
        cairo_move_to(cr, up[i], 214);
        cairo_line_to(cr, up[i] + 9, 225);
        cairo_line_to(cr, up[i] - 9, 225);
        cairo_close_path(cr); cairo_fill(cr);
        cairo_move_to(cr, up[i], 252);
        cairo_line_to(cr, up[i] - 9, 241);
        cairo_line_to(cr, up[i] + 9, 241);
        cairo_close_path(cr); cairo_fill(cr);
    }
    bk_dot(cr, "#123A7A", 107, 272, 9);

    cairo_restore(cr);
}

/* ------------------------------------------------------------------ NXT */
static void bk_draw_nxt(cairo_t *cr, int w, int h) {
    cairo_save(cr);
    bk_begin_n(cr, w, h, 3.8, 202.2, 0, 266.1);

    bk_fill(cr, "#86888C", 20, 0, 166, 26, 5);       /* A B C and USB */
    bk_text(cr, "#2E3034", 42,  16, 9, TRUE, FALSE, "A");
    bk_text(cr, "#2E3034", 78,  16, 9, TRUE, FALSE, "B");
    bk_text(cr, "#2E3034", 114, 16, 9, TRUE, FALSE, "C");
    bk_fill(cr, "#B9BBBF", 140, 4, 38, 18, 3);
    bk_text(cr, "#2E3034", 147, 17, 8, TRUE, FALSE, "USB");

    bk_fill(cr, "#BEC1C6", 12, 22, 182, 222, 16);
    bk_fill(cr, "#EFF1F3", 12, 18, 182, 222, 16);
    bk_fill(cr, "#DCDEE2", 4,   62, 14, 52, 6);      /* the side ridges */
    bk_fill(cr, "#DCDEE2", 188, 62, 14, 52, 6);

    bk_fill(cr, "#9DA0A5", 42, 36, 122, 92, 5);      /* the screen */
    bk_fill(cr, "#A8BE9C", 47, 41, 112, 82, 3);

    for (int i = 0; i < 4; i++)                      /* speaker grille */
        bk_fill(cr, "#6E7278", 168, 112 + i * 8, 18, 3.4, 1.7);

    bk_fill(cr, "#C9CBCF", 101, 130, 4, 18, 0);
    bk_fill(cr, "#EF8019", 86, 146, 34, 34, 5);      /* enter */
    bk_hex(cr, "#C3C6CB");                           /* the arrows, outward */
    cairo_move_to(cr, 46, 163); cairo_line_to(cr, 74, 150);
    cairo_line_to(cr, 74, 176); cairo_close_path(cr); cairo_fill(cr);
    cairo_move_to(cr, 160, 163); cairo_line_to(cr, 132, 150);
    cairo_line_to(cr, 132, 176); cairo_close_path(cr); cairo_fill(cr);
    bk_fill(cr, "#8E9196", 88, 188, 30, 17, 5);      /* back */

    bk_text(cr, "#5E6166", 103, 232, 23, TRUE, TRUE, "nxt");

    bk_fill(cr, "#86888C", 20, 240, 166, 26, 5);     /* 1 2 3 4 */
    bk_text(cr, "#2E3034", 40,  257, 9, TRUE, FALSE, "1");
    bk_text(cr, "#2E3034", 76,  257, 9, TRUE, FALSE, "2");
    bk_text(cr, "#2E3034", 112, 257, 9, TRUE, FALSE, "3");
    bk_text(cr, "#2E3034", 148, 257, 9, TRUE, FALSE, "4");

    cairo_restore(cr);
}

/* ------------------------------------------------------------------ EV3 */

/* A rounded rectangle filled top to bottom, for the bezel and the foot. */
static void bk_vgrad(cairo_t *cr, const char *top, const char *bottom,
                     double x, double y, double w, double h, double r) {
    unsigned int a[3] = {0, 0, 0}, b[3] = {0, 0, 0};
    sscanf(top + 1, "%02x%02x%02x", &a[0], &a[1], &a[2]);
    sscanf(bottom + 1, "%02x%02x%02x", &b[0], &b[1], &b[2]);
    cairo_pattern_t *p = cairo_pattern_create_linear(0, y, 0, y + h);
    cairo_pattern_add_color_stop_rgb(p, 0, a[0] / 255.0, a[1] / 255.0, a[2] / 255.0);
    cairo_pattern_add_color_stop_rgb(p, 1, b[0] / 255.0, b[1] / 255.0, b[2] / 255.0);
    cairo_set_source(cr, p);
    bk_rrect(cr, x, y, w, h, r);
    cairo_fill(cr);
    cairo_pattern_destroy(p);
}

/* A closed polygon from x,y pairs. */
static void bk_poly(cairo_t *cr, const char *hex, const double *pt, int n) {
    bk_hex(cr, hex);
    cairo_new_path(cr);
    cairo_move_to(cr, pt[0], pt[1]);
    for (int i = 1; i < n; i++) cairo_line_to(cr, pt[i * 2], pt[i * 2 + 1]);
    cairo_close_path(cr);
    cairo_fill(cr);
}

/* The red the buttons glow with: bright in the middle, gone at the edge. */
static void bk_glow(cairo_t *cr, double cx, double cy, double r) {
    cairo_pattern_t *p = cairo_pattern_create_radial(cx, cy, 0, cx, cy, r);
    cairo_pattern_add_color_stop_rgba(p, 0.00, 1.00, 0.945, 0.933, 1.0);
    cairo_pattern_add_color_stop_rgba(p, 0.25, 1.00, 0.294, 0.243, 0.95);
    cairo_pattern_add_color_stop_rgba(p, 1.00, 0.898, 0.188, 0.169, 0.0);
    cairo_set_source(cr, p);
    cairo_new_path(cr);
    cairo_arc(cr, cx, cy, r, 0, 2 * G_PI);
    cairo_fill(cr);
    cairo_pattern_destroy(p);
}

static void bk_draw_ev3(cairo_t *cr, int w, int h) {
    cairo_save(cr);
    bk_begin_n(cr, w, h, 6, 170, 0, 254);

    /* the ridges either side, behind the body */
    bk_fill(cr, "#E4E5E7", 6,   49, 14, 159, 3);
    bk_fill(cr, "#E4E5E7", 156, 49, 14, 159, 3);

    bk_fill(cr, "#B9BABD", 15, 3, 142, 251, 9);      /* the edge below */

    /* the body: white, a grey bezel over the screen, a darker foot */
    cairo_save(cr);
    bk_rrect(cr, 15, 0, 142, 252, 9);
    cairo_clip(cr);
    bk_vgrad(cr, "#F7F7F8", "#ECECEE", 15, 0,   142, 252, 0);
    bk_vgrad(cr, "#E2E3E5", "#C9CACD", 15, 0,   142, 118, 0);
    bk_fill(cr, "#C3C4C7", 15, 112, 142, 6, 0);
    bk_vgrad(cr, "#B2B3B6", "#9FA0A4", 15, 218, 142, 34, 0);
    bk_fill(cr, "#A5A6A9", 15, 218, 142, 1.6, 0);
    cairo_restore(cr);

    /* the screen: a black window with a grey LCD in it */
    bk_fill(cr, "#1A1A1B", 28, 22, 116, 70, 6);
    bk_fill(cr, "#3E4041", 37, 26, 98, 62, 1.5);
    bk_fill(cr, "#575A5B", 38, 27, 96, 60, 1);
    bk_text(cr, "#1C1E1E", 86, 31.6, 5.6, TRUE, TRUE, "EV3");
    cairo_new_path(cr);
    bk_hex(cr, "#1C1E1E");                           /* battery and rules */
    cairo_set_line_width(cr, 0.7);
    bk_rrect(cr, 120, 28.2, 12, 4.4, 1);
    cairo_stroke(cr);
    cairo_new_path(cr);
    cairo_rectangle(cr, 121.2, 29.3, 8.4, 2.2);
    cairo_fill(cr);
    cairo_move_to(cr, 38, 34);   cairo_line_to(cr, 134, 34);
    cairo_move_to(cr, 38, 46);   cairo_line_to(cr, 121, 46);
    cairo_stroke(cr);
    cairo_new_path(cr);
    bk_rrect(cr, 123, 47.5, 6, 38, 1);               /* scroll bar */
    cairo_stroke(cr);
    cairo_new_path(cr);
    cairo_rectangle(cr, 124, 48.6, 4, 3.4);
    cairo_fill(cr);

    /* the four tabs: run, files, apps, settings */
    cairo_set_line_width(cr, 0.9);
    cairo_set_line_join(cr, CAIRO_LINE_JOIN_ROUND);
    cairo_set_line_cap(cr, CAIRO_LINE_CAP_ROUND);
    cairo_new_path(cr);                              /* the open one, run */
    cairo_move_to(cr, 44, 45.5);  cairo_line_to(cr, 44, 39);
    cairo_arc(cr, 46, 39, 2, G_PI, 3 * G_PI / 2);
    cairo_line_to(cr, 59, 37);
    cairo_arc(cr, 59, 39, 2, -G_PI / 2, 0);
    cairo_line_to(cr, 61, 45.5);
    cairo_stroke(cr);
    for (int i = 0; i < 3; i++) {
        cairo_new_path(cr);
        bk_rrect(cr, 66 + i * 20, 37, 15, 8.5, 2);
        cairo_stroke(cr);
    }
    cairo_new_path(cr);
    cairo_arc(cr, 52.5, 41.4, 3, 0, 2 * G_PI);       /* run: circle + triangle */
    cairo_stroke(cr);
    cairo_new_path(cr);
    cairo_move_to(cr, 51.6, 39.9); cairo_line_to(cr, 54.4, 41.4);
    cairo_line_to(cr, 51.6, 42.9); cairo_close_path(cr);
    cairo_fill(cr);
    cairo_new_path(cr);                              /* files: a page */
    cairo_move_to(cr, 71, 39);     cairo_line_to(cr, 75.2, 39);
    cairo_line_to(cr, 77, 40.8);   cairo_line_to(cr, 77, 44);
    cairo_line_to(cr, 71, 44);     cairo_close_path(cr);
    cairo_stroke(cr);
    cairo_new_path(cr);                              /* apps: a grid */
    for (int r = 0; r < 2; r++)
        for (int c = 0; c < 3; c++) {
            cairo_move_to(cr, 91 + c * 3,     39.4 + r * 3.5);
            cairo_line_to(cr, 92.6 + c * 3,   39.4 + r * 3.5);
        }
    cairo_stroke(cr);
    cairo_new_path(cr);                              /* settings: a wrench */
    cairo_move_to(cr, 109.6, 43.6); cairo_line_to(cr, 116, 38.4);
    cairo_stroke(cr);
    cairo_new_path(cr);
    cairo_arc(cr, 117.2, 38.2, 1.5, 0, 2 * G_PI);
    cairo_stroke(cr);
    cairo_new_path(cr);

    /* the little grey tab, with a corner cut off it */
    {
        const double tab[] = { 24, 122,  58, 122,  58, 133,  54, 137,  24, 137 };
        bk_poly(cr, "#C7C8CB", tab, 5);
    }

    /* the buttons: an octagon of up and down, a pill either side, a square
     * in the middle */
    {
        const double out[] = { 71,130, 77,128, 95,128, 101,130, 109,138,
                               109,190, 101,198, 95,200, 77,200, 71,198,
                               63,190, 63,138 };
        const double in[]  = { 72,132, 78,130, 94,130, 100,132, 107,139,
                               107,189, 100,196, 94,198, 78,198, 72,196,
                               65,189, 65,139 };
        bk_poly(cr, "#3A3A3D", out, 12);
        bk_poly(cr, "#C5C6C9", in, 12);
    }
    bk_fill(cr, "#3A3A3D", 39,  152, 37, 24, 12);
    bk_fill(cr, "#C5C6C9", 41,  154, 33, 20, 10);
    bk_fill(cr, "#3A3A3D", 104, 152, 31, 24, 12);
    bk_fill(cr, "#C5C6C9", 106, 154, 27, 20, 10);
    bk_fill(cr, "#3A3A3D", 76,  152.5, 24, 24, 5);
    bk_fill(cr, "#E9EAEC", 78,  154.5, 20, 20, 3.4);
    bk_fill(cr, "#B7B8BB", 79.4, 155.9, 17.2, 17.2, 2);

    /* lit red from underneath, in the gaps either side of the middle */
    bk_glow(cr, 66.5, 163.5, 9);
    bk_glow(cr, 105.5, 163.5, 9);
    bk_hex(cr, "#FF5A4D");
    cairo_set_line_width(cr, 1.1);
    cairo_set_line_cap(cr, CAIRO_LINE_CAP_ROUND);
    cairo_new_path(cr);
    cairo_move_to(cr, 63, 163.5);  cairo_line_to(cr, 77, 163.5);
    cairo_move_to(cr, 99, 163.5);  cairo_line_to(cr, 113, 163.5);
    cairo_stroke(cr);
    cairo_new_path(cr);

    /* the name, pressed into the foot: a shade under, a highlight over */
    bk_text(cr, "#8F9094", 23, 236.5, 14.5, TRUE, FALSE, "EV3");
    cairo_new_path(cr);
    bk_text(cr, "#E1E2E4", 23, 235.4, 14.5, TRUE, FALSE, "EV3");
    cairo_new_path(cr);

    cairo_restore(cr);
}

/* ------------------------------------------------------- Robot Inventor */

static void bk_ring(cairo_t *cr, const char *hex, double cx, double cy,
                    double r, double width) {
    bk_hex(cr, hex);
    cairo_set_line_width(cr, width);
    cairo_new_path(cr);
    cairo_arc(cr, cx, cy, r, 0, 2 * G_PI);
    cairo_stroke(cr);
}

/* One lit LED of the matrix: white, with a soft cold halo so it reads as
 * light on a white hub. */
static void bk_led_glow(cairo_t *cr, double cx, double cy, double r) {
    cairo_pattern_t *p = cairo_pattern_create_radial(cx, cy, 0, cx, cy, r);
    cairo_pattern_add_color_stop_rgba(p, 0.00, 1.00, 1.00, 1.00, 1.0);
    cairo_pattern_add_color_stop_rgba(p, 0.45, 0.74, 0.86, 1.00, 0.70);
    cairo_pattern_add_color_stop_rgba(p, 1.00, 0.62, 0.78, 0.98, 0.0);
    cairo_set_source(cr, p);
    cairo_new_path(cr);
    cairo_arc(cr, cx, cy, r, 0, 2 * G_PI);
    cairo_fill(cr);
    cairo_pattern_destroy(p);
}

/* The Robot Inventor and the SPIKE Prime hub are the same hub in two
 * colours: teal port housings on the one, yellow on the other. */
static void bk_draw_pup_hub(cairo_t *cr, int w, int h,
                            const char *side, const char *side_dark) {
    static const char *smile[5] = { "11011", "11011", "00000", "10001", "01110" };
    cairo_save(cr);
    bk_begin_n(cr, w, h, 5, 179, 0, 257);

    /* the port housings, showing either side of the body */
    bk_fill(cr, side, 5,   26, 10, 78, 3);
    bk_fill(cr, side, 169, 26, 10, 78, 3);
    bk_fill(cr, side, 5,   150, 10, 78, 3);
    bk_fill(cr, side, 169, 150, 10, 78, 3);
    bk_fill(cr, side_dark, 5,   60, 10, 10, 1);
    bk_fill(cr, side_dark, 169, 60, 10, 10, 1);
    bk_fill(cr, side_dark, 5,   184, 10, 10, 1);
    bk_fill(cr, side_dark, 169, 184, 10, 10, 1);

    bk_fill(cr, "#BDBFC3", 10, 3, 164, 254, 11);      /* the edge below */
    cairo_save(cr);
    bk_rrect(cr, 10, 0, 164, 254, 11);
    cairo_clip(cr);
    bk_vgrad(cr, "#FBFBFC", "#EEEFF1", 10, 0, 164, 254, 0);
    cairo_restore(cr);

    /* the screw holes in the corners */
    const double hole[4][2] = { {23, 13}, {161, 13}, {23, 241}, {161, 241} };
    for (int i = 0; i < 4; i++) {
        bk_dot(cr, "#D3D5D9", hole[i][0], hole[i][1], 6.6);
        bk_dot(cr, "#B4B7BC", hole[i][0], hole[i][1], 4.6);
        bk_dot(cr, "#E7E8EA", hole[i][0] + 0.6, hole[i][1] + 0.8, 3.4);
    }

    /* where the logo sits: a plain square, left blank */
    bk_fill(cr, "#E1E3E6", 39, 24, 21, 21, 2.5);
    bk_fill(cr, "#F4F5F6", 40.2, 25.2, 18.6, 18.6, 1.8);

    /* the Bluetooth button: a grey ring with the rune faintly on it */
    bk_dot(cr, "#F7F8F9", 144, 35, 12.5);
    bk_ring(cr, "#C3C6CB", 144, 35, 12.5, 2.2);
    bk_hex(cr, "#C9CCD1");
    cairo_set_line_width(cr, 1.1);
    cairo_set_line_cap(cr, CAIRO_LINE_CAP_ROUND);
    cairo_set_line_join(cr, CAIRO_LINE_JOIN_ROUND);
    cairo_new_path(cr);
    cairo_move_to(cr, 140.5, 31.5); cairo_line_to(cr, 147, 38);
    cairo_line_to(cr, 143.5, 41);   cairo_line_to(cr, 143.5, 29);
    cairo_line_to(cr, 147, 32);     cairo_line_to(cr, 140.5, 38.5);
    cairo_stroke(cr);

    /* the port letters down both edges */
    const char *left[3] = { "A", "C", "E" }, *right[3] = { "B", "D", "F" };
    for (int i = 0; i < 3; i++) {
        bk_text(cr, "#D2D4D8", 23,  84 + i * 46, 9, TRUE, TRUE, left[i]);
        cairo_new_path(cr);
        bk_text(cr, "#D2D4D8", 161, 84 + i * 46, 9, TRUE, TRUE, right[i]);
        cairo_new_path(cr);
    }

    /* the 5 x 5 light matrix, smiling */
    for (int r = 0; r < 5; r++)
        for (int c = 0; c < 5; c++) {
            double x = 52 + c * 16.4, y = 74 + r * 16.4;
            if (smile[r][c] == '1') {
                bk_led_glow(cr, x + 6.5, y + 6.5, 12);
                bk_fill(cr, "#FFFFFF", x, y, 13, 13, 2.6);
            } else {
                bk_fill(cr, "#DFE2E6", x, y, 13, 13, 2.6);
            }
        }

    /* the foot: left and right arrows in one pill, the centre button
     * standing out of it */
    bk_fill(cr, "#D6D9DD", 34, 205, 116, 24, 12);
    bk_fill(cr, "#F6F7F8", 35.2, 206.2, 113.6, 21.6, 10.8);
    bk_hex(cr, "#C2C5CA");
    cairo_set_line_width(cr, 1.3);
    cairo_new_path(cr);
    cairo_move_to(cr, 52, 213.5); cairo_line_to(cr, 47.5, 217); cairo_line_to(cr, 52, 220.5);
    cairo_move_to(cr, 132, 213.5); cairo_line_to(cr, 136.5, 217); cairo_line_to(cr, 132, 220.5);
    cairo_stroke(cr);
    bk_dot(cr, "#E9EBEE", 92, 217, 19.5);
    bk_ring(cr, "#BFC2C7", 92, 217, 17.2, 3.2);
    bk_dot(cr, "#FDFDFD", 92, 217, 14.6);
    bk_dot(cr, "#F1F2F4", 92, 219, 10);
    bk_dot(cr, "#FFFFFF", 91, 215.5, 8.5);

    cairo_restore(cr);
}

static void bk_draw_inventor(cairo_t *cr, int w, int h) {
    bk_draw_pup_hub(cr, w, h, "#1A9C95", "#127A74");
}

static void bk_draw_spike(cairo_t *cr, int w, int h) {
    bk_draw_pup_hub(cr, w, h, "#F4C20D", "#C89A00");
}

/* ------------------------------------------------------------ Technic Hub */

static void bk_tab(cairo_t *cr, double x, double y0, double y1) {
    bk_fill(cr, "#8E9298", x, y0, 22, y1 - y0, 4);
    bk_fill(cr, "#A3A7AC", x + 1.2, y0 + 1.2, 19.6, y1 - y0 - 2.4, 3.2);
    bk_fill(cr, "#7C8086", x + 5, y0 + 20, 12, y1 - y0 - 40, 2);   /* the recess */
    double hy[2] = { y0 + 11, y1 - 11 };
    for (int i = 0; i < 2; i++) {
        bk_dot(cr, "#6F737A", x + 11, hy[i], 7.4);
        bk_dot(cr, "#F2F3F5", x + 11, hy[i], 4.8);
    }
}

static void bk_draw_technic(cairo_t *cr, int w, int h) {
    cairo_save(cr);
    bk_begin_n(cr, w, h, -22, 230, -24, 236);

    /* the mounting tabs, behind the body */
    bk_tab(cr, 0,   1,   62);
    bk_tab(cr, 186, 1,   62);
    bk_tab(cr, 0,   140, 201);
    bk_tab(cr, 186, 140, 201);

    /* the upper body: side panels a shade darker than the raised middle */
    bk_fill(cr, "#BFC3C8", 21, 3, 166, 138, 3);
    bk_fill(cr, "#D6D9DD", 21, 1, 166, 137, 3);
    bk_fill(cr, "#C7CACF", 42.4, 0, 124.4, 138, 2.5);
    bk_vgrad(cr, "#E8EAED", "#DEE1E4", 43.6, 0, 122, 137, 2);

    /* the light strip at the top */
    bk_fill(cr, "#C9CCD0", 97, 0, 13, 30, 1.5);
    bk_vgrad(cr, "#F7F8F9", "#E9EBED", 98.2, 0, 10.6, 28.6, 1);

    /* the port marks, embossed: D B on the left, C A on the right */
    const char *pl[2] = { "D", "B" }, *pr[2] = { "C", "A" };
    for (int i = 0; i < 2; i++) {
        double y = 18 + i * 52;
        cairo_set_line_width(cr, 0.9);
        bk_hex(cr, "#CDD0D4");
        cairo_new_path(cr);
        bk_rrect(cr, 43, y, 11, 22, 2);
        cairo_stroke(cr);
        cairo_new_path(cr);
        bk_rrect(cr, 155, y, 11, 22, 2);
        cairo_stroke(cr);
        cairo_new_path(cr);
        bk_text(cr, "#C3C7CC", 48.5, y + 15, 8, TRUE, TRUE, pl[i]);
        cairo_new_path(cr);
        bk_text(cr, "#C3C7CC", 160.5, y + 15, 8, TRUE, TRUE, pr[i]);
        cairo_new_path(cr);
    }

    /* the green button in its white frame */
    bk_fill(cr, "#D2D5D9", 87.4, 42.4, 33, 33, 5);
    bk_fill(cr, "#F6F7F8", 88.4, 43.4, 31, 31, 4.5);
    bk_fill(cr, "#36A86B", 91.6, 46.6, 24.6, 24.6, 3.2);
    bk_vgrad(cr, "#5FD192", "#43BE7D", 92.4, 47.4, 23, 23, 2.8);

    /* the foot: wider, with a blank square where the logo sits */
    bk_fill(cr, "#BDC1C6", 21, 138, 166, 76, 4);
    bk_vgrad(cr, "#ECEEF0", "#E1E4E7", 21, 136, 166, 76, 4);
    bk_fill(cr, "#D0D3D7", 92, 155, 24, 24, 1.5);
    bk_fill(cr, "#E9EBEE", 93, 156, 22, 22, 1);

    cairo_restore(cr);
}

/* ------------------------------------------------------------ BOOST Move Hub */

static void bk_stud(cairo_t *cr, double cx, double cy, const char *base) {
    bk_dot(cr, "#C9CCD0", cx + 0.6, cy + 1.2, 8.4);
    bk_dot(cr, base, cx, cy, 8.0);
    bk_ring(cr, "#D9DCDF", cx, cy, 6.2, 1.0);
    bk_dot(cr, "#FFFFFF", cx - 2.4, cy - 2.6, 2.0);
}

static void bk_draw_boost(cairo_t *cr, int w, int h) {
    cairo_save(cr);
    bk_begin_n(cr, w, h, 0, 144, 0, 392);
    const double u = 24;

    /* the hub under the plates: full width at the top and the foot,
     * narrower round the middle */
    bk_fill(cr, "#BFC3C8", 0, 3, 144, 128, 4);
    bk_vgrad(cr, "#EEF0F2", "#E2E5E8", 0, 0, 144, 128, 4);
    bk_fill(cr, "#C6C9CE", 12, 128, 120, 120, 2);
    bk_fill(cr, "#BFC3C8", 0, 250, 144, 142, 4);
    bk_vgrad(cr, "#EEF0F2", "#E2E5E8", 0, 248, 144, 142, 4);

    /* studs on the outer columns, top block and foot */
    for (int r = 0; r < 5; r++) {
        bk_stud(cr, 12, 14 + r * u, "#F0F2F4");
        bk_stud(cr, 132, 14 + r * u, "#F0F2F4");
    }
    for (int r = 0; r < 5; r++) {
        bk_stud(cr, 12, 272 + r * u, "#F0F2F4");
        bk_stud(cr, 132, 272 + r * u, "#F0F2F4");
    }

    /* the raised plate down the middle, four studs wide */
    bk_fill(cr, "#C3C6CB", 24, 2, 96, 390, 3);
    bk_vgrad(cr, "#FAFBFC", "#F0F2F4", 24, 0, 96, 388, 3);
    for (int r = 0; r < 4; r++)
        for (int c = 0; c < 4; c++)
            bk_stud(cr, 36 + c * u, 14 + r * u, "#F8F9FA");
    for (int r = 0; r < 8; r++)
        for (int c = 0; c < 4; c++)
            bk_stud(cr, 36 + c * u, 198 + r * u, "#F8F9FA");

    /* the panel with the green button and the light slit */
    bk_fill(cr, "#DADDE0", 30, 100, 84, 88, 3);
    bk_fill(cr, "#F4F5F7", 31, 101, 82, 86, 2.5);
    bk_fill(cr, "#2E9C62", 58, 112, 28, 28, 3);
    bk_vgrad(cr, "#5FCB8E", "#3FB676", 59, 113, 26, 26, 2.6);
    bk_fill(cr, "#C9CCD0", 67.5, 152, 9, 28, 1.5);
    bk_vgrad(cr, "#FFFFFF", "#ECEEF0", 68.5, 153, 7, 26, 1);

    cairo_restore(cr);
}
