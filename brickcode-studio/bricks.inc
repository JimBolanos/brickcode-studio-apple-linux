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
static double bk_scale_n(int w, int h, double y0, double y1) {
    return MIN(w / 210.0, h / 272.0) * BK_SCALE * (BK_H / (y1 - y0));
}
static void bk_begin_n(cairo_t *cr, int w, int h,
                       double x0, double x1, double y0, double y1) {
    double s = bk_scale_n(w, h, y0, y1);
    cairo_translate(cr, w / 2.0, h / 2.0);
    cairo_scale(cr, s, s);
    cairo_translate(cr, -(x0 + x1) / 2, -(y0 + y1) / 2);
}

/* The app's own icon, the same shapes as brickcode-studio.svg, drawn here
 * so the masthead needs neither librsvg nor an installed image file. */
static void bk_draw_logo(cairo_t *cr, int w, int h) {
    cairo_save(cr);
    double s = MIN(w, h) / 512.0;
    cairo_translate(cr, (w - 512 * s) / 2, (h - 512 * s) / 2);
    cairo_scale(cr, s, s);

    bk_fill(cr, "#14161B", 8, 8, 496, 496, 112);     /* the tile */
    bk_rrect(cr, 76, 76, 360, 360, 64);              /* turquoise frame */
    bk_hex(cr, "#14C8B4");
    cairo_set_line_width(cr, 20);
    cairo_stroke(cr);

    bk_fill(cr, "#F4F6F8", 124, 124, 264, 164, 30);  /* the face */
    bk_fill(cr, "#14161B", 188, 168, 28, 34, 9);
    bk_fill(cr, "#14161B", 296, 168, 28, 34, 9);
    cairo_new_path(cr);                              /* smile */
    cairo_move_to(cr, 198, 232);
    cairo_curve_to(cr, 236.7, 260, 275.3, 260, 314, 232);
    cairo_set_line_width(cr, 18);
    cairo_set_line_cap(cr, CAIRO_LINE_CAP_ROUND);
    cairo_stroke(cr);

    cairo_arc(cr, 164, 362, 34, 0, 2 * G_PI);        /* ring, square, play */
    bk_hex(cr, "#0085F3");
    cairo_set_line_width(cr, 16);
    cairo_stroke(cr);
    bk_fill(cr, "#14C8B4", 222, 328, 68, 68, 18);
    cairo_new_path(cr);
    cairo_move_to(cr, 332, 328);
    cairo_line_to(cr, 386, 362);
    cairo_line_to(cr, 332, 396);
    cairo_close_path(cr);
    bk_hex(cr, "#00B044");
    cairo_set_line_width(cr, 12);                    /* round corners */
    cairo_set_line_join(cr, CAIRO_LINE_JOIN_ROUND);
    cairo_stroke_preserve(cr);
    cairo_fill(cr);

    cairo_restore(cr);
}

/* ------------------------------------------------------------------ RCX */
/* A stud seen almost from above: its side, its face and a little shine. */
static void bk_rcx_stud(cairo_t *cr, const char *side, const char *face,
                    const char *shine, double x, double y) {
    bk_dot(cr, side, x, y + 7, 27);
    bk_dot(cr, face, x, y, 27);
    bk_hex(cr, shine);
    cairo_set_line_width(cr, 4);
    cairo_new_path(cr);
    cairo_arc(cr, x, y, 21, G_PI * 0.95, G_PI * 1.75);
    cairo_stroke(cr);
}

/* Laid out in the pixels of the photograph it was measured on: six studs
 * across, inputs above the screen and outputs below it. */
static void bk_draw_rcx(cairo_t *cr, int w, int h) {
    cairo_save(cr);
    bk_begin_n(cr, w, h, 32, 728, 68, 1075);

    bk_fill(cr, "#B8930C", 52, 84, 656, 991, 22);    /* the edge below */
    bk_fill(cr, "#B8930C", 32, 822, 696, 253, 16);
    bk_fill(cr, "#F4C81B", 52, 74, 656, 990, 22);    /* the yellow face */
    bk_fill(cr, "#D9AE12", 42, 392, 676, 246, 8);    /* the middle panel */
    bk_fill(cr, "#F7CE24", 42, 396, 676, 236, 8);
    bk_fill(cr, "#D9AE12", 32, 810, 696, 254, 16);   /* the wider foot */
    bk_fill(cr, "#F4C81B", 32, 816, 696, 248, 16);

    bk_fill(cr, "#161618", 135, 68, 206, 38, 10);    /* the infrared window */
    bk_fill(cr, "#161618", 419, 68, 209, 38, 10);
    bk_fill(cr, "#0C0C0D", 338, 68, 84, 74, 18);
    bk_fill(cr, "#4A4C50", 396, 80, 8, 46, 4);

    for (int i = 0; i < 6; i++)
        bk_rcx_stud(cr, "#B8930C", "#F9D431", "#FFE98A", 170 + i * 84, 178);

    for (int side = 0; side < 2; side++) {           /* slots on the sides */
        bk_fill(cr, "#8F7209", 66 + side * 596, 276, 32, 64, 7);
        bk_fill(cr, "#8F7209", 66 + side * 596, 686, 32, 64, 7);
    }

    for (int port = 0; port < 3; port++) {
        bk_fill(cr, "#666967", 129 + port * 168, 222, 166, 166, 6);   /* 1 2 3 */
        bk_fill(cr, "#18191B", 129 + port * 168, 640, 166, 166, 6);   /* A B C */
    }
    for (int i = 0; i < 6; i++)
        for (int row = 0; row < 2; row++) {
            bk_rcx_stud(cr, "#424442", "#7B7E7C", "#A9ACAA", 170 + i * 84, 262 + row * 82);
            bk_rcx_stud(cr, "#050506", "#28292C", "#60636A", 170 + i * 84, 680 + row * 82);
        }

    for (int port = 0; port < 3; port++) {
        static const char *const in[] = { "1", "2", "3" };
        static const char *const out[] = { "A", "B", "C" };
        bk_text(cr, "#141416", 246 + port * 134, 440, 46, TRUE, TRUE, in[port]);
        bk_text(cr, "#141416", 246 + port * 134, 622, 46, TRUE, TRUE, out[port]);
    }

    bk_text(cr, "#141416", 122, 422, 32, TRUE, TRUE, "View");
    bk_text(cr, "#141416", 638, 422, 32, TRUE, TRUE, "Prgm");
    bk_text(cr, "#141416", 122, 535, 30, TRUE, TRUE, "On-Off");
    bk_text(cr, "#141416", 638, 535, 32, TRUE, TRUE, "Run");
    static const struct { const char *edge, *face; int x, y; } button[] = {
        { "#000000", "#29292C",  80, 434 }, { "#7D807D", "#C3C6C2", 594, 434 },
        { "#8E1B17", "#D7332D",  80, 548 }, { "#0E6A31", "#1C9C4B", 594, 548 },
    };
    for (int i = 0; i < 4; i++) {
        bk_fill(cr, button[i].edge, button[i].x, button[i].y + 8, 86, 46, 13);
        bk_fill(cr, button[i].face, button[i].x, button[i].y, 86, 46, 13);
    }

    bk_hex(cr, "#3A3F37");                           /* the screen */
    cairo_new_path(cr);
    cairo_move_to(cr, 208, 462);
    cairo_curve_to(cr, 300, 446, 460, 446, 552, 462);
    cairo_line_to(cr, 552, 562);
    cairo_curve_to(cr, 460, 578, 300, 578, 208, 562);
    cairo_close_path(cr);
    cairo_fill(cr);
    bk_fill(cr, "#AEB9A8", 222, 466, 316, 92, 12);
    bk_dot(cr, "#2F3629", 428, 486, 9);              /* the running figure */
    bk_hex(cr, "#2F3629");
    cairo_set_line_width(cr, 8);
    cairo_set_line_cap(cr, CAIRO_LINE_CAP_ROUND);
    cairo_new_path(cr);
    cairo_move_to(cr, 428, 499); cairo_line_to(cr, 428, 524);
    cairo_move_to(cr, 428, 505); cairo_line_to(cr, 411, 517);
    cairo_move_to(cr, 428, 505); cairo_line_to(cr, 448, 511);
    cairo_move_to(cr, 428, 524); cairo_line_to(cr, 412, 544);
    cairo_move_to(cr, 428, 524); cairo_line_to(cr, 446, 542);
    cairo_stroke(cr);
    bk_fill(cr, "#2F3629", 488, 482, 12, 62, 3);     /* the program number */

    for (int i = 0; i < 6; i++)                      /* the studs of the foot */
        for (int row = 0; row < 3; row++)
            if (row == 0 || i < 2 || i > 3)
                bk_rcx_stud(cr, "#B8930C", "#F9D431", "#FFE98A",
                        170 + i * 84, 852 + row * 88);
    bk_fill(cr, "#D9AE12", 318, 906, 124, 116, 10);  /* plain: no logo */
    bk_fill(cr, "#F7CE24", 322, 908, 116, 108, 8);

    cairo_save(cr);
    cairo_translate(cr, 66, 940);
    cairo_rotate(cr, G_PI / 2);
    bk_text(cr, "#141416", 0, 0, 46, TRUE, TRUE, "RCX");
    cairo_restore(cr);

    cairo_restore(cr);
}

/* ---------------------------------------------------------------- Scout */
static void bk_poly(cairo_t *cr, const char *hex, const double *pt, int n);
static void bk_vgrad(cairo_t *cr, const char *top, const char *bottom,
                     double x, double y, double w, double h, double r);

/* From photographs of the real one, on the same box as the RCX, with rounded
 * corners at the top, corners cut at the foot, and the reliefs of its case,
 * with a straight shaded strip from ear to ear.
 * The infrared window reaches the top. */
static void bk_scout_case(cairo_t *cr, const char *hex, double dy) {
    bk_hex(cr, hex);
    cairo_new_path(cr);
    cairo_save(cr);
    cairo_translate(cr, 0, dy);
    cairo_move_to(cr, 150, 94); cairo_line_to(cr, 610, 94);
    cairo_line_to(cr, 624, 70);
    cairo_line_to(cr, 672, 74);
    cairo_curve_to(cr, 704, 78, 718, 100, 718, 140);
    cairo_line_to(cr, 718, 440); cairo_line_to(cr, 728, 452); cairo_line_to(cr, 728, 718);
    cairo_line_to(cr, 718, 730); cairo_line_to(cr, 718, 1022);
    cairo_line_to(cr, 640, 1066);                    /* the foot corners are cut */
    cairo_line_to(cr, 120, 1066);
    cairo_line_to(cr, 42, 1022); cairo_line_to(cr, 42, 730);
    cairo_line_to(cr, 32, 718); cairo_line_to(cr, 32, 452); cairo_line_to(cr, 42, 440);
    cairo_line_to(cr, 42, 140);
    cairo_curve_to(cr, 42, 100, 56, 78, 88, 74);
    cairo_line_to(cr, 136, 70);
    cairo_close_path(cr);
    cairo_restore(cr);
    cairo_fill(cr);
}
static void bk_draw_scout(cairo_t *cr, int w, int h) {
    cairo_save(cr);
    bk_begin_n(cr, w, h, 32, 728, 68, 1075);
    bk_scout_case(cr, "#125493", 9);
    bk_fill(cr, "#1758A2", 134, 69, 492, 40, 0);      /* the shaded strip on top */
    bk_scout_case(cr, "#1F7CD4", 0);
    for (int side = -1; side <= 1; side += 2) {      /* the square base under the cuts */
        bk_hex(cr, "#1763AC");
        cairo_new_path(cr);
        cairo_move_to(cr, 380 + side * 334, 1018);
        cairo_line_to(cr, 380 + side * 256, 1066);
        cairo_line_to(cr, 380 + side * 256, 1075);
        cairo_line_to(cr, 380 + side * 334, 1075);
        cairo_close_path(cr);
        cairo_fill(cr);
    }
    bk_fill(cr, "#4A9EE6", 34, 452, 692, 4, 0);      /* the ledges of the middle */
    bk_fill(cr, "#176BBA", 34, 716, 692, 5, 0);
    for (int side = -1; side <= 1; side += 2) {      /* the reliefs of the top corners */
        bk_hex(cr, "#3593E2");
        cairo_new_path(cr);
        cairo_move_to(cr, 380 + side * 334, 160);
        cairo_curve_to(cr, 380 + side * 334, 112, 380 + side * 318, 86, 380 + side * 284, 82);
        cairo_line_to(cr, 380 + side * 250, 80);
        cairo_close_path(cr);
        cairo_fill(cr);
    }
    for (int side = 0; side < 2; side++) {
        const double y[4] = { 199, 368, 705, 883 };
        for (int i = 0; i < 4; i++) {
            bk_fill(cr, "#0D4378", 52 + side * 619, y[i], 37, 64, 5);
            bk_fill(cr, "#1968B8", 60 + side * 619, y[i] + 14, 21, 36, 9);
        }
    }
    const double stud[4][2] = { { 249, 123 }, { 503, 123 }, { 503, 183 }, { 589, 183 } };
    for (int i = 0; i < 4; i++)
        bk_rcx_stud(cr, "#135C9F", "#2E8CE2", "#7CC0F8", stud[i][0], stud[i][1]);

    bk_fill(cr, "#0C0D0F", 307, 90, 146, 214, 46);
    bk_fill(cr, "#0C0D0F", 307, 68, 146, 90, 26);    /* up to the very top */
    bk_fill(cr, "#22252A", 326, 80, 108, 90, 22);
    bk_fill(cr, "#3A3E45", 318, 130, 10, 108, 5);
    bk_fill(cr, "#8F9BA6", 318, 252, 38, 14, 7);

    cairo_set_line_cap(cr, CAIRO_LINE_CAP_ROUND);
    cairo_set_line_width(cr, 6);
    bk_hex(cr, "#FFFFFF");
    cairo_new_path(cr);
    cairo_arc(cr, 154, 128, 10, 0, 2 * G_PI);
    for (int i = 0; i < 8; i++) {
        double a = i * G_PI / 4;
        cairo_move_to(cr, 154 + 17 * cos(a), 128 + 17 * sin(a));
        cairo_line_to(cr, 154 + 23 * cos(a), 128 + 23 * sin(a));
    }
    cairo_stroke(cr);
    bk_dot(cr, "#135C9F", 160, 182, 25);
    bk_dot(cr, "#F4E53A", 160, 180, 15);
    bk_dot(cr, "#FFFBC4", 156, 176, 5);
    const double hole[3][2] = { { 246, 182 }, { 338, 346 }, { 422, 346 } };
    for (int i = 0; i < 3; i++) {
        bk_dot(cr, "#3A92E0", hole[i][0], hole[i][1], 26);
        bk_dot(cr, "#0F4C92", hole[i][0], hole[i][1], 19);
        bk_dot(cr, "#74838C", hole[i][0], hole[i][1] + 2, 12);
    }

    for (int side = -1; side <= 1; side += 2) {
        double x = 380 + side * 174;
        bk_fill(cr, "#C79600", x - 88, 224, 176, 170, 4);
        bk_fill(cr, "#F7C316", x - 88, 220, 176, 170, 4);
        bk_fill(cr, "#050506", x - 88, 742, 176, 170, 4);
        bk_fill(cr, "#18191B", x - 88, 738, 176, 170, 4);
        for (int row = 0; row < 2; row++)
            for (int i = -1; i <= 1; i += 2) {
                bk_rcx_stud(cr, "#BB8E00", "#FFD02C", "#FFE98A", x + i * 43, 259 + row * 86);
                bk_rcx_stud(cr, "#050506", "#28292C", "#60636A", x + i * 43, 781 + row * 87);
            }
    }
    bk_text(cr, "#FFFFFF", 90,  321, 46, TRUE, TRUE, "1");
    bk_text(cr, "#FFFFFF", 674, 310, 46, TRUE, TRUE, "2");
    bk_text(cr, "#FFFFFF", 90,  826, 46, TRUE, TRUE, "A");
    bk_text(cr, "#FFFFFF", 674, 810, 46, TRUE, TRUE, "B");
    bk_text(cr, "#FFFFFF", 258, 432, 36, TRUE, TRUE, "Motion");
    bk_text(cr, "#FFFFFF", 392, 432, 36, TRUE, TRUE, "Touch");
    bk_text(cr, "#FFFFFF", 515, 432, 36, TRUE, TRUE, "Light");
    bk_text(cr, "#FFFFFF", 130, 462, 33, TRUE, TRUE, "Select");
    bk_text(cr, "#FFFFFF", 628, 450, 33, TRUE, TRUE, "Change");
    bk_text(cr, "#FFFFFF", 132, 580, 33, TRUE, TRUE, "On-Off");
    bk_text(cr, "#FFFFFF", 646, 564, 33, TRUE, TRUE, "Run");
    bk_text(cr, "#FFFFFF", 232, 710, 38, TRUE, TRUE, "Time");
    bk_text(cr, "#FFFFFF", 382, 709, 50, TRUE, TRUE, "SCOUT");
    bk_text(cr, "#FFFFFF", 540, 708, 38, TRUE, TRUE, "FX");
    static const struct { const char *edge, *face; int x, y; } button[] = {
        { "#000000", "#202226",  84, 486 }, { "#8A8F91", "#D3D6D4", 606, 472 },
        { "#8E1B17", "#D7332D",  86, 604 }, { "#0A5C2B", "#169248", 606, 588 },
    };
    for (int i = 0; i < 4; i++) {
        bk_fill(cr, button[i].edge, button[i].x, button[i].y + 8, 86, 46, 9);
        bk_fill(cr, button[i].face, button[i].x, button[i].y, 86, 46, 9);
    }
    bk_fill(cr, "#12263A", 208, 456, 346, 208, 10);
    bk_fill(cr, "#8A9C8D", 218, 466, 326, 188, 6);
    bk_fill(cr, "#657767", 314, 474, 3, 130, 0);
    bk_fill(cr, "#657767", 428, 474, 3, 130, 0);
    bk_fill(cr, "#657767", 224, 608, 314, 3, 0);
    bk_text(cr, "#34423A", 267, 492, 22, TRUE, TRUE, "Forward");
    bk_text(cr, "#34423A", 372, 492, 22, TRUE, TRUE, "Reverse");
    const char *const mode[] = { "Seek Light", "Avoid", "Wait for", "Bounce" };
    for (int i = 0; i < 4; i++)
        bk_text(cr, "#34423A", 486, 492 + i * 28, 21, TRUE, TRUE, mode[i]);
    bk_dot(cr, "#34423A", 252, 631, 10);
    bk_fill(cr, "#34423A", 364, 619, 16, 24, 3);
    for (int side = -1; side <= 1; side += 2)
        for (int up = -1; up <= 1; up += 2) {
            double x = 380 + side * 43, y = 820 + up * 49;
            const double tri[] = { x, y + up * 24, x + 27, y - up * 20, x - 27, y - up * 20 };
            bk_poly(cr, "#98A6AD", tri, 3);
        }
    for (int i = 0; i < 4; i++)
        for (int row = 0; row < 2; row++) {
            const double x[4] = { 163, 249, 511, 597 };
            bk_rcx_stud(cr, "#135C9F", "#2E8CE2", "#7CC0F8", x[i], 953 + row * 82);
        }
    /* plain: no logo */
    bk_fill(cr, "#176BBA", 320, 966, 120, 84, 6);
    bk_fill(cr, "#2787DD", 324, 968, 112, 76, 4);
    cairo_restore(cr);
}

/* ------------------------------------------------------------------ NXT */
/* Laid out in the pixels of the photograph it was measured on. The NXT
 * Screen window puts the live LCD and the keys on this drawing, so it uses
 * these numbers too. */
#define NXT_X0 128.0
#define NXT_X1 763.0
#define NXT_Y0 131.0
#define NXT_Y1 1095.0

/* an arrow key with soft corners; tip is the pointed end, base the flat one */
static void bk_nxt_arrow(cairo_t *cr, double tip, double base) {
    cairo_new_path(cr);
    cairo_move_to(cr, tip, 682);
    cairo_line_to(cr, base, 636);
    cairo_line_to(cr, base, 728);
    cairo_close_path(cr);
}

static void bk_draw_nxt(cairo_t *cr, int w, int h) {
    cairo_save(cr);
    bk_begin_n(cr, w, h, NXT_X0, NXT_X1, NXT_Y0, NXT_Y1);

    bk_fill(cr, "#66696E", 178, 131, 530, 90, 16);   /* A B C and USB */
    bk_fill(cr, "#54575C", 574, 140, 4, 52, 2);
    bk_fill(cr, "#66696E", 150, 990, 585, 105, 18);  /* 1 2 3 4 */
    {
        static const char *const out[] = { "A", "B", "C" }, *const in[] = { "1", "2", "3", "4" };
        for (int i = 0; i < 3; i++)
            bk_text(cr, "#E4E6E9", 262 + i * 124, 178, 40, TRUE, TRUE, out[i]);
        bk_text(cr, "#E4E6E9", 640, 176, 32, TRUE, TRUE, "USB");
        for (int i = 0; i < 4; i++)
            bk_text(cr, "#E4E6E9", 240 + i * 137, 1076, 40, TRUE, TRUE, in[i]);
    }

    for (int edge = 1; edge >= 0; edge--) {          /* shade, then white */
        const char *c = edge ? "#B7BBC0" : "#EDEFF1";
        double d = edge ? 8 : 0;
        bk_fill(cr, c, 156, 192 + d, 572, 833, 30);
        bk_fill(cr, c, 141, 288 + d, 40, 192, 18);   /* the side ridges */
        bk_fill(cr, c, 128, 694 + d, 48, 212, 20);
        bk_fill(cr, c, 704, 294 + d, 43, 192, 18);
        bk_fill(cr, c, 716, 694 + d, 47, 212, 20);
    }

    bk_fill(cr, "#D3D6DA", 244, 274, 408, 280, 22);  /* the screen */
    bk_fill(cr, "#34393A", 256, 286, 384, 256, 14);
    bk_fill(cr, "#9DBA8C", 266, 296, 364, 236, 8);

    for (int i = 0; i < 4; i++)                      /* speaker slots */
        bk_fill(cr, "#4C5055", 700, 572 + i * 34, 30, 11, 5);

    bk_fill(cr, "#CED1D5", 444, 554, 7, 74, 3);
    bk_fill(cr, "#D0D3D7", 388, 624, 117, 216, 22);  /* the well of the keys */
    bk_fill(cr, "#E4E6E9", 393, 629, 107, 206, 18);
    bk_fill(cr, "#B95E0C", 401, 640, 91, 93, 12);    /* enter */
    bk_fill(cr, "#EF8019", 401, 636, 91, 90, 12);
    bk_fill(cr, "#60646A", 400, 767, 91, 62, 14);    /* back */
    bk_fill(cr, "#8E9196", 400, 767, 91, 56, 14);

    cairo_set_line_join(cr, CAIRO_LINE_JOIN_ROUND);  /* the arrows, outward */
    for (int i = 0; i < 2; i++) {
        double tip = i ? 606 : 285, base = i ? 535 : 356;
        bk_nxt_arrow(cr, tip, base);
        bk_hex(cr, "#70747A");
        cairo_set_line_width(cr, 18);
        cairo_stroke_preserve(cr);
        bk_hex(cr, "#C3C6CB");
        cairo_fill_preserve(cr);
        cairo_set_line_width(cr, 8);
        cairo_stroke(cr);
    }

    bk_fill(cr, "#D3D6DA", 404, 866, 85, 89, 6);     /* plain: no logo */
    bk_fill(cr, "#E9EBED", 408, 870, 77, 81, 4);

    bk_text(cr, "#54575C", 232, 1002, 62, TRUE, TRUE, "N");
    bk_text(cr, "#54575C", 289, 1002, 62, TRUE, TRUE, "X");
    bk_text(cr, "#54575C", 344, 1002, 62, TRUE, TRUE, "T");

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


/* LEGO WeDo 2.0 Smart Hub (45301), traced from a photo: 4 x 8 studs, the
 * green button under the light at the top, two ports on the bottom edge and
 * a Technic plate showing on each side. */
static void bk_draw_wedo(cairo_t *cr, int w, int h) {
    cairo_save(cr);
    bk_begin_n(cr, w, h, 0, 375, -90, 628);

    /* side plates with their four holes */
    bk_fill(cr, "#9AA0A8", 0, 131, 60, 245, 3);
    bk_fill(cr, "#9AA0A8", 315, 131, 60, 245, 3);
    for (int i = 0; i < 4; i++) {
        double y = 160 + i * 63.5;
        bk_dot(cr, "#B9BFC6", 28, y, 18);
        bk_dot(cr, "#3A3E44", 28, y, 11);
        bk_dot(cr, "#B9BFC6", 347, y, 18);
        bk_dot(cr, "#3A3E44", 347, y, 11);
    }

    /* the body, rounded more at the top */
    bk_fill(cr, "#BDBFC3", 49, 0, 273, 538, 24);
    bk_fill(cr, "#BDBFC3", 49, 30, 273, 508, 4);
    bk_vgrad(cr, "#FBFBFC", "#E9EBEE", 52, 1, 267, 530, 18);

    /* the groove around the light window */
    bk_hex(cr, "#C3C6CB");
    cairo_set_line_width(cr, 5);
    cairo_new_path(cr);
    cairo_move_to(cr, 118, 8);
    cairo_line_to(cr, 118, 180);
    cairo_curve_to(cr, 118, 192, 124, 196, 136, 196);
    cairo_line_to(cr, 242, 196);
    cairo_curve_to(cr, 251, 196, 254, 190, 254, 180);
    cairo_line_to(cr, 254, 8);
    cairo_stroke(cr);

    /* the light, and the green button below it */
    bk_fill(cr, "#1E7E92", 146, 1, 82, 172, 4);
    bk_vgrad(cr, "#A9E4F4", "#46C3E2", 149, 2, 76, 99, 2);
    bk_led_glow(cr, 185, 71, 40);
    bk_fill(cr, "#1F7A55", 155, 103, 64, 64, 5);
    bk_vgrad(cr, "#35B46F", "#279A5E", 159, 107, 56, 56, 4);

    /* studs: the top two rows have only the outer columns */
    const double sx[4] = { 79, 149, 219, 289 };
    const double sy[6] = { 95, 164, 235, 303, 371, 440 };
    for (int r = 0; r < 6; r++)
        for (int c = 0; c < 4; c++) {
            if (r < 2 && (c == 1 || c == 2)) continue;
            bk_dot(cr, "#A2A6AD", sx[c] + 2, sy[r] + 4, 22);
            bk_dot(cr, "#F6F7F8", sx[c], sy[r], 20);
            bk_dot(cr, "#E0E2E6", sx[c], sy[r], 15);
            bk_text(cr, "#B4B8BE", sx[c], sy[r] + 4, 11, TRUE, TRUE, "LEGO");
            cairo_new_path(cr);
        }

    /* speaker holes */
    bk_dot(cr, "#33363B", 184, 335, 4.5);
    bk_dot(cr, "#33363B", 184, 403, 4.5);

    /* the two port marks on the bottom edge */
    bk_hex(cr, "#B4B8BE");
    cairo_set_line_width(cr, 4);
    for (int i = 0; i < 2; i++) {
        double x = 72 + i * 137;
        cairo_new_path(cr);
        cairo_move_to(cr, x, 536);
        cairo_line_to(cr, x, 500);
        cairo_curve_to(cr, x, 492, x + 4, 488, x + 14, 488);
        cairo_line_to(cr, x + 24, 488);
        cairo_move_to(cr, x + 61, 488);
        cairo_line_to(cr, x + 71, 488);
        cairo_curve_to(cr, x + 81, 488, x + 85, 492, x + 85, 500);
        cairo_line_to(cr, x + 85, 536);
        cairo_move_to(cr, x + 29, 501);
        cairo_line_to(cr, x + 37, 488);
        cairo_line_to(cr, x + 45, 501);
        cairo_move_to(cr, x + 49, 488);
        cairo_line_to(cr, x + 56, 501);
        cairo_line_to(cr, x + 63, 488);
        cairo_stroke(cr);
    }
    cairo_restore(cr);
}


/* LEGO Powered Up Hub (88009, "City Hub" in Pybricks), traced from a photo:
 * 4 x 8 studs, the light at the top edge and the green button below it. Same
 * scale as the WeDo 2.0 hub, which has the same footprint. */
static void bk_draw_city(cairo_t *cr, int w, int h) {
    cairo_save(cr);
    bk_begin_n(cr, w, h, 0, 388, -87, 857);

    bk_fill(cr, "#BDBFC3", 0, 0, 388, 768, 7);
    bk_vgrad(cr, "#FBFBFC", "#E9EBEE", 2, 1, 384, 758, 6);

    /* studs: the two rows beside the button have only the outer columns */
    const double sx[4] = { 49, 145, 243, 339 };
    for (int r = 0; r < 8; r++)
        for (int c = 0; c < 4; c++) {
            double y = 48 + r * 96;
            if ((r == 1 || r == 2) && (c == 1 || c == 2)) continue;
            bk_dot(cr, "#A2A6AD", sx[c] + 2, y + 5, 31);
            bk_dot(cr, "#F6F7F8", sx[c], y, 29);
            bk_dot(cr, "#E0E2E6", sx[c], y, 22);
            bk_text(cr, "#B4B8BE", sx[c], y + 6, 16, TRUE, TRUE, "LEGO");
            cairo_new_path(cr);
        }

    /* the light pipe on the top edge */
    bk_fill(cr, "#7FBF9E", 176, 0, 36, 94, 3);
    bk_vgrad(cr, "#E2FCEB", "#B4F0CB", 179, 1, 30, 90, 2);
    bk_led_glow(cr, 194, 52, 34);

    /* the green button in its white frame */
    bk_fill(cr, "#C3C6CB", 136, 128, 116, 116, 17);
    bk_fill(cr, "#F7F8F9", 140, 132, 108, 108, 14);
    bk_fill(cr, "#1F7A55", 147, 139, 94, 94, 8);
    bk_vgrad(cr, "#35B46F", "#279A5E", 152, 144, 84, 84, 6);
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
    bk_fill(cr, "#8E9298", x, y0, 18.3, y1 - y0, 4);
    bk_fill(cr, "#A3A7AC", x + 1, y0 + 1.2, 16.3, y1 - y0 - 2.4, 3.2);
    bk_fill(cr, "#7C8086", x + 4.2, y0 + 20, 10, y1 - y0 - 40, 2);   /* the recess */
    double hy[2] = { y0 + 11, y1 - 11 };
    for (int i = 0; i < 2; i++) {
        bk_dot(cr, "#6F737A", x + 9.15, hy[i], 6.5);
        bk_dot(cr, "#F2F3F5", x + 9.15, hy[i], 4.2);
    }
}

/* The Technic Move Hub seen from the face with the button, motor C end down.
 * 384 x 720 design units, x centred on 0. */
static void bk_move_art(cairo_t *cr) {
    /* beam tabs with pin holes, behind the side frames */
    const double tab[3][2] = { { 28, 46 }, { 114, 46 }, { 198, 132 } };
    const double hole[5] = { 51, 137, 220, 264, 308 };
    for (int side = -1; side <= 1; side += 2) {
        for (int i = 0; i < 3; i++) {
            bk_fill(cr, "#8E9298", side * 168 - 24, tab[i][0], 48, tab[i][1], 18);
            bk_fill(cr, "#A3A7AC", side * 168 - 22, tab[i][0] + 2, 44, tab[i][1] - 4, 16);
        }
        for (int i = 0; i < 5; i++) {
            bk_dot(cr, "#6F737A", side * 172, hole[i], 15);
            bk_dot(cr, "#F2F3F5", side * 172, hole[i], 10);
        }
        /* the A or B output: a red axle hub on the side, between two lugs,
         * and on the end next to it */
        bk_fill(cr, "#A81F26", side * 162 - 13, 79, 26, 30, 6);
        bk_fill(cr, "#D93A41", side * 162 - 11, 81, 22, 24, 5);
        bk_fill(cr, "#A81F26", side * 131 - 13, 17, 26, 20, 6);
        bk_fill(cr, "#D93A41", side * 131 - 11, 19, 22, 16, 5);

        /* the side frame */
        bk_fill(cr, "#7C8086", side * 130 - 26, 30, 52, 468, 9);
        bk_fill(cr, "#9599A0", side * 130 - 24, 30, 48, 464, 8);

        /* the light grey lugs beside the battery cover */
        bk_fill(cr, "#BDC1C6", side * 124 - 20, 496, 40, 172, 5);
        bk_fill(cr, "#DADDE0", side * 124 - 18, 496, 36, 169, 4);
        for (int i = 0; i < 2; i++) {
            bk_dot(cr, "#A9ADB3", side * 126, 527 + i * 85, 15);
            bk_dot(cr, "#F2F3F5", side * 126, 527 + i * 85, 10);
        }
        /* lamp sockets at the two corners of the A B end */
        bk_fill(cr, "#C9CCD0", side * 95 - 14, 0, 28, 34, 11);
        bk_fill(cr, "#E9EBEE", side * 95 - 12, 2, 24, 30, 9);
    }

    /* the motor C output */
    bk_fill(cr, "#A81F26", -17, 700, 34, 20, 6);
    bk_fill(cr, "#D93A41", -15, 700, 30, 17, 5);
    bk_fill(cr, "#C9CCD0", -66, 650, 132, 62, 6);
    bk_fill(cr, "#E1E4E7", -66, 650, 132, 58, 6);

    /* the shell and the battery cover */
    bk_fill(cr, "#BDC1C6", -112, 9, 224, 397, 10);
    bk_vgrad(cr, "#EEF0F2", "#E3E6E9", -112, 7, 224, 396, 10);
    bk_fill(cr, "#BDC1C6", -108, 404, 216, 264, 6);
    bk_vgrad(cr, "#E8EAED", "#DEE1E4", -108, 406, 216, 258, 6);
    bk_fill(cr, "#B4B8BE", -108, 402, 216, 4, 0);

    /* the green button in its white frame */
    bk_fill(cr, "#D2D5D9", -31, 80, 62, 62, 9);
    bk_fill(cr, "#F6F7F8", -29, 82, 58, 58, 8);
    bk_fill(cr, "#36A86B", -23, 88, 46, 46, 6);
    bk_vgrad(cr, "#5FD192", "#43BE7D", -21.5, 89.5, 43, 43, 5);

    /* the motor letters, embossed like the port marks of the other hubs */
    const struct { double x, y; const char *name; } mark[3] = {
        { -80, 94, "A" }, { 80, 94, "B" }, { 0, 612, "C" } };
    for (int i = 0; i < 3; i++) {
        cairo_new_path(cr);
        bk_ring(cr, "#AEB3B9", mark[i].x, mark[i].y, 19, 3);
        cairo_new_path(cr);
        bk_text(cr, "#8E949B", mark[i].x, mark[i].y + 8, 23, TRUE, TRUE, mark[i].name);
        cairo_new_path(cr);
    }

    /* the light strip */
    bk_fill(cr, "#C9CCD0", -11, 172, 22, 72, 5);
    bk_vgrad(cr, "#F7F8F9", "#E4E7EA", -8.5, 174.5, 17, 67, 3);
}

static void bk_draw_move(cairo_t *cr, int w, int h) {
    cairo_save(cr);
    bk_begin_n(cr, w, h, -192, 192, 0, 720);
    bk_move_art(cr);
    cairo_restore(cr);
}

/* The DUPLO train base (10874) from above, yellow coupling to the right.
 * Centred on 0,0; 8 columns of studs, 40 apart, with 6 in the outer rows. */
static void bk_duplo_art(cairo_t *cr) {
    const double p = 40;

    /* buffers at the four corners and the two couplings, under the body */
    for (int sx = -1; sx <= 1; sx += 2)
        for (int sy = -1; sy <= 1; sy += 2) {
            bk_fill(cr, "#101114", sx * 171 - 11, sy * 58 - 15, 22, 30, 6);
            bk_fill(cr, "#2C2F34", sx * 171 - 9, sy * 58 - 13, 18, 26, 5);
        }
    bk_fill(cr, "#101114", -196, -6, 34, 12, 4);           /* black pin */
    bk_dot(cr, "#101114", -198, 0, 13);
    bk_dot(cr, "#33363C", -198, 0, 9);
    bk_fill(cr, "#D9A800", 160, -10, 30, 20, 4);           /* yellow hook */
    bk_dot(cr, "#F6C700", 203, 0, 23);
    bk_dot(cr, "#101114", 205, 0, 10);
    bk_fill(cr, "#101114", 205, -8, 23, 16, 0);

    bk_fill(cr, "#0E0F11", -167, -85, 334, 174, 32);
    bk_fill(cr, "#4A4E55", -166, -86, 332, 170, 31);       /* lit edge */
    bk_fill(cr, "#24262A", -164, -83, 328, 166, 29);

    /* the two openings, between the 2nd and 3rd column and the 6th and 7th */
    for (int side = -1; side <= 1; side += 2) {
        bk_fill(cr, "#4A4E55", side * 2 * p - 10, -33, 20, 68, 3);
        bk_fill(cr, "#08090A", side * 2 * p - 9, -34, 18, 66, 2);
    }

    for (int row = 0; row < 4; row++) {
        int edge = row == 0 || row == 3;                   /* 6 studs, centred */
        for (int col = edge; col < 8 - edge; col++) {
            double x = (col - 3.5) * p, y = (row - 1.5) * p;
            bk_dot(cr, "#0E0F11", x + 0.8, y + 1.8, 12.5);
            bk_dot(cr, "#54585F", x, y, 12);
            bk_dot(cr, "#2C2F34", x, y + 0.8, 11);
            bk_dot(cr, "#141518", x, y, 7);
            bk_dot(cr, "#80858D", x - 5, y - 7, 1.8);
        }
    }
    bk_dot(cr, "#54585F", 0, 0, 7);                        /* middle screw */
    bk_dot(cr, "#141518", 0, 0, 4);

    bk_dot(cr, "#0E0F11", 3 * p + 0.8, 1.8, 13);           /* the yellow socket */
    bk_dot(cr, "#F6C700", 3 * p, 0, 12);
    bk_dot(cr, "#A67F00", 3 * p, 0, 6);
}

static void bk_draw_duplo(cairo_t *cr, int w, int h) {
    cairo_save(cr);
    bk_begin_n(cr, w, h, -86, 86, -228, 212);
    cairo_rotate(cr, -G_PI / 2);                            /* hook at the top */
    bk_duplo_art(cr);
    cairo_restore(cr);
}

static void bk_draw_technic(cairo_t *cr, int w, int h) {
    cairo_save(cr);
    bk_begin_n(cr, w, h, -18.7, 191.3, -24, 236);

    /* the mounting tabs, behind the body */
    bk_tab(cr, 0,   1,   62);
    bk_tab(cr, 154.4, 1,   62);
    bk_tab(cr, 0,   140, 201);
    bk_tab(cr, 154.4, 140, 201);

    /* the upper body: side panels a shade darker than the raised middle */
    bk_fill(cr, "#BFC3C8", 17.4, 3, 137.8, 138, 3);
    bk_fill(cr, "#D6D9DD", 17.4, 1, 137.8, 137, 3);
    bk_fill(cr, "#C7CACF", 35.2, 0, 103.3, 138, 2.5);
    bk_vgrad(cr, "#E8EAED", "#DEE1E4", 36.2, 0, 101.3, 137, 2);

    /* the light strip at the top */
    bk_fill(cr, "#C9CCD0", 80.5, 0, 10.8, 30, 1.5);
    bk_vgrad(cr, "#F7F8F9", "#E9EBED", 81.5, 0, 8.8, 28.6, 1);

    /* the port marks, embossed: D B on the left, C A on the right */
    const char *pl[2] = { "D", "B" }, *pr[2] = { "C", "A" };
    for (int i = 0; i < 2; i++) {
        double y = 18 + i * 52;
        cairo_set_line_width(cr, 0.9);
        bk_hex(cr, "#CDD0D4");
        cairo_new_path(cr);
        bk_rrect(cr, 35.7, y, 9.1, 22, 2);
        cairo_stroke(cr);
        cairo_new_path(cr);
        bk_rrect(cr, 128.7, y, 9.1, 22, 2);
        cairo_stroke(cr);
        cairo_new_path(cr);
        bk_text(cr, "#C3C7CC", 40.3, y + 15, 8, TRUE, TRUE, pl[i]);
        cairo_new_path(cr);
        bk_text(cr, "#C3C7CC", 133.2, y + 15, 8, TRUE, TRUE, pr[i]);
        cairo_new_path(cr);
    }

    /* the green button in its white frame */
    bk_fill(cr, "#D2D5D9", 71.8, 44.4, 29, 29, 4.5);
    bk_fill(cr, "#F6F7F8", 72.7, 45.3, 27.2, 27.2, 4);
    bk_fill(cr, "#36A86B", 75.5, 48.1, 21.6, 21.6, 3);
    bk_vgrad(cr, "#5FD192", "#43BE7D", 76.2, 48.8, 20.2, 20.2, 2.5);

    /* the foot: wider, with a blank square where the logo sits */
    bk_fill(cr, "#BDC1C6", 17.4, 138, 137.8, 76, 4);
    bk_vgrad(cr, "#ECEEF0", "#E1E4E7", 17.4, 136, 137.8, 76, 4);
    bk_fill(cr, "#D0D3D7", 76.3, 155, 20, 20, 1.5);
    bk_fill(cr, "#E9EBEE", 77.3, 156, 18, 18, 1);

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

/* ------------------------------------------------------------------ Spybot */

static void bk_path(cairo_t *cr, const double *p, int n) {
    /* n points; straight edges, closed */
    cairo_new_path(cr);
    cairo_move_to(cr, p[0], p[1]);
    for (int i = 1; i < n; i++) cairo_line_to(cr, p[i * 2], p[i * 2 + 1]);
    cairo_close_path(cr);
}

static void bk_draw_spybot(cairo_t *cr, int w, int h) {
    cairo_save(cr);
    /* Seen from above, from a photograph of the real one, with its clear
     * plastic in blue. The coordinates are the photograph's; x = 535 is the
     * middle, and whatever comes in pairs is mirrored about it. */
    bk_begin_n(cr, w, h, 265, 805, 42, 1055);
    cairo_set_line_join(cr, CAIRO_LINE_JOIN_ROUND);

    /* the two fins at the back, clear blue with studs along them */
    const double fin[] = { 322,45, 412,45, 412,125, 360,150, 330,200, 316,300,
                           315,442, 283,405, 280,248, 268,230, 268,135 };
    const double lip[] = { 334,62, 396,62, 396,112, 345,140, 312,196, 300,300,
                           299,402, 294,394, 292,240, 282,224, 282,142 };
    for (int side = 0; side < 2; side++) {
        double a[22], b[22];
        for (int i = 0; i < 22; i++) {
            a[i] = side && i % 2 == 0 ? 1070 - fin[i] : fin[i];
            b[i] = side && i % 2 == 0 ? 1070 - lip[i] : lip[i];
        }
        bk_path(cr, a, 11); bk_hex(cr, "#0A3577"); cairo_fill(cr);
        bk_path(cr, b, 11); bk_hex(cr, "#1C68C9"); cairo_fill(cr);
        double x = side ? 1070 - 302 : 302;
        bk_dot(cr, "#062556", side ? 743 : 327, 108, 19);
        for (int i = 0; i < 3; i++) {
            bk_dot(cr, "#08326F", x, 218 + i * 68, 23);
            bk_dot(cr, "#3C93EC", x, 216 + i * 68, 16);
            bk_dot(cr, "#A9D6FF", x - 5, 210 + i * 68, 5);
        }
    }

    /* the grey body under the front half */
    const double body[] = { 318,440, 302,455, 288,520, 283,640, 265,735,
                            265,865, 290,950, 340,998, 730,998, 780,950,
                            805,865, 805,735, 787,640, 782,520, 768,455,
                            752,440 };
    const double deck[] = { 326,446, 312,462, 299,524, 294,642, 276,738,
                            276,860, 299,942, 346,985, 724,985, 771,942,
                            794,860, 794,738, 776,642, 771,524, 758,462,
                            744,446 };
    bk_path(cr, body, 16); bk_hex(cr, "#868988"); cairo_fill(cr);
    bk_path(cr, deck, 16); bk_hex(cr, "#B4B7B6"); cairo_fill(cr);
    for (int side = 0; side < 2; side++) {
        double x = side ? 772 : 298;
        for (int i = 0; i < 2; i++) {
            bk_dot(cr, "#828584", x, 773 + i * 64, 24);
            bk_dot(cr, "#D6D8D7", x, 773 + i * 64, 17);
            bk_dot(cr, "#A3A6A5", x, 773 + i * 64, 8);
        }
    }

    /* the small white knob that peeps out behind the canopy */
    bk_dot(cr, "#DADBD9", 535, 108, 24);

    /* the long clear canopy, the circuit board showing through */
    cairo_save(cr);
    cairo_new_path(cr);
    cairo_move_to(cr, 388, 112);
    cairo_curve_to(cr, 440, 100, 630, 100, 682, 112);
    cairo_curve_to(cr, 718, 122, 728, 200, 735, 310);
    cairo_curve_to(cr, 746, 420, 748, 540, 742, 660);
    cairo_line_to(cr, 328, 660);
    cairo_curve_to(cr, 322, 540, 324, 420, 335, 310);
    cairo_curve_to(cr, 342, 200, 352, 122, 388, 112);
    cairo_close_path(cr);
    cairo_clip(cr);
    bk_vgrad(cr, "#2179DC", "#0B4398", 318, 100, 436, 565, 0);

    bk_fill(cr, "#11749C", 368, 196, 334, 366, 18);       /* the board */
    bk_fill(cr, "#0F668C", 400, 530, 270, 80, 10);
    for (int i = 0; i < 6; i++) {                         /* its tracks */
        bk_fill(cr, "#2F9CC4", 385 + i * 9, 390, 4, 150, 0);
        bk_fill(cr, "#2F9CC4", 640 + i * 9, 420, 4, 120, 0);
    }
    bk_fill(cr, "#072547", 618, 362, 70, 70, 6);          /* chips */
    bk_fill(cr, "#072547", 392, 262, 46, 72, 5);
    bk_fill(cr, "#072547", 566, 392, 34, 44, 4);
    for (int i = 0; i < 5; i++) {
        bk_fill(cr, "#BFE3F5", 606, 368 + i * 13, 12, 6, 0);
        bk_fill(cr, "#BFE3F5", 688, 368 + i * 13, 12, 6, 0);
    }
    for (int i = 0; i < 4; i++) {                         /* small parts */
        bk_fill(cr, "#CDE9F8", 450 + i * 34, 224, 20, 12, 2);
        bk_fill(cr, "#CDE9F8", 456 + i * 30, 290, 12, 24, 2);
        bk_fill(cr, "#E6C16A", 612 + i * 20, 470, 10, 22, 2);
    }
    bk_fill(cr, "#9CC3DC", 505, 372, 36, 102, 18);        /* the crystal */
    bk_fill(cr, "#D4ECFA", 512, 384, 9, 76, 4);
    bk_fill(cr, "#061A33", 462, 488, 140, 52, 16);        /* the capacitor */
    bk_fill(cr, "#8FB9D6", 484, 497, 28, 12, 3);
    bk_fill(cr, "#8FB9D6", 552, 497, 28, 12, 3);

    /* the two bright bands where the light catches the plastic */
    const double band[2][3] = { { 364, 254, 334 }, { 380, 342, 302 } };
    for (int i = 0; i < 2; i++) {
        cairo_set_source_rgba(cr, 0.45, 0.78, 1, 0.45);
        bk_rrect(cr, band[i][0] - 8, band[i][1] - 16, band[i][2] + 16, 32, 16);
        cairo_fill(cr);
        cairo_set_source_rgba(cr, 0.88, 0.96, 1, 0.92);
        bk_rrect(cr, band[i][0], band[i][1] - 6, band[i][2], 12, 6);
        cairo_fill(cr);
    }
    cairo_set_source_rgba(cr, 1, 1, 1, 0.20);
    bk_rrect(cr, 346, 180, 34, 380, 17);
    cairo_fill(cr);
    cairo_restore(cr);

    /* the edge of the canopy */
    cairo_new_path(cr);
    cairo_move_to(cr, 388, 112);
    cairo_curve_to(cr, 440, 100, 630, 100, 682, 112);
    cairo_curve_to(cr, 718, 122, 728, 200, 735, 310);
    cairo_curve_to(cr, 746, 420, 748, 540, 742, 660);
    cairo_line_to(cr, 328, 660);
    cairo_curve_to(cr, 322, 540, 324, 420, 335, 310);
    cairo_curve_to(cr, 342, 200, 352, 122, 388, 112);
    cairo_close_path(cr);
    bk_hex(cr, "#0A3577");
    cairo_set_line_width(cr, 9);
    cairo_stroke(cr);

    /* the grey plate that carries the lights, the sensor and the buttons */
    for (int pass = 0; pass < 2; pass++) {
        cairo_new_path(cr);
        cairo_move_to(cr, 320, 662);
        cairo_curve_to(cr, 400, 600, 470, 570, 535, 570);
        cairo_curve_to(cr, 600, 570, 670, 600, 750, 662);
        cairo_line_to(cr, 742, 708);
        cairo_line_to(cr, 650, 722);
        cairo_line_to(cr, 602, 784);
        cairo_line_to(cr, 602, 905);
        cairo_line_to(cr, 578, 952);
        cairo_line_to(cr, 492, 952);
        cairo_line_to(cr, 468, 905);
        cairo_line_to(cr, 468, 784);
        cairo_line_to(cr, 420, 722);
        cairo_line_to(cr, 328, 708);
        cairo_close_path(cr);
        bk_hex(cr, pass ? "#8E9190" : "#CDD0CF");
        if (pass) { cairo_set_line_width(cr, 6); cairo_stroke(cr); }
        else cairo_fill(cr);
    }

    /* the six lights in an arc, one of them on */
    const double led[6][2] = { {422, 674}, {456, 632}, {506, 608},
                               {564, 608}, {614, 632}, {648, 674} };
    for (int i = 0; i < 6; i++) {
        bk_dot(cr, "#777A79", led[i][0], led[i][1], 20);
        bk_dot(cr, i == 3 ? "#6BE33C" : "#152238", led[i][0], led[i][1], 14);
        bk_dot(cr, i == 3 ? "#E9FFD8" : "#8FA6C4", led[i][0] - 4, led[i][1] - 4, 4);
    }

    /* the light sensor in its pointed plate */
    const double eye[] = { 486,686, 584,686, 592,704, 552,754, 518,754, 478,704 };
    bk_path(cr, eye, 6); bk_hex(cr, "#E0E2E1"); cairo_fill(cr);
    bk_path(cr, eye, 6); bk_hex(cr, "#8E9190");
    cairo_set_line_width(cr, 5); cairo_stroke(cr);
    bk_dot(cr, "#5F6261", 535, 716, 21);
    bk_dot(cr, "#14161A", 535, 716, 15);
    bk_dot(cr, "#FFFFFF", 530, 711, 4);

    /* the black button and the white one with its arrow */
    bk_fill(cr, "#6F7271", 508, 796, 54, 52, 8);
    bk_fill(cr, "#1B1D20", 512, 800, 46, 44, 6);
    bk_fill(cr, "#34373C", 522, 810, 26, 24, 5);
    bk_fill(cr, "#8E9190", 508, 862, 54, 56, 8);
    bk_fill(cr, "#F1F2F0", 512, 866, 46, 48, 6);
    const double play[] = { 525,877, 549,890, 525,903 };
    bk_path(cr, play, 3); bk_hex(cr, "#868988"); cairo_fill(cr);

    /* the clear blue nose, with its four studs */
    for (int pass = 0; pass < 2; pass++) {
        cairo_save(cr);
        cairo_new_path(cr);
        cairo_move_to(cr, 335, 905);
        cairo_line_to(cr, 386, 905);
        cairo_line_to(cr, 386, 868);
        cairo_curve_to(cr, 386, 850, 398, 842, 415, 842);
        cairo_line_to(cr, 460, 842);
        cairo_line_to(cr, 468, 905);
        cairo_line_to(cr, 494, 952);
        cairo_line_to(cr, 576, 952);
        cairo_line_to(cr, 602, 905);
        cairo_line_to(cr, 610, 842);
        cairo_line_to(cr, 655, 842);
        cairo_curve_to(cr, 672, 842, 684, 850, 684, 868);
        cairo_line_to(cr, 684, 905);
        cairo_line_to(cr, 735, 905);
        cairo_line_to(cr, 730, 992);
        cairo_curve_to(cr, 708, 1045, 665, 1055, 610, 1055);
        cairo_line_to(cr, 460, 1055);
        cairo_curve_to(cr, 405, 1055, 362, 1045, 340, 992);
        cairo_close_path(cr);
        if (pass) {
            bk_hex(cr, "#0A3577");
            cairo_set_line_width(cr, 8);
            cairo_stroke(cr);
        } else {
            cairo_clip(cr);
            bk_vgrad(cr, "#2580E0", "#0C4AA2", 330, 842, 410, 213, 0);
            cairo_set_source_rgba(cr, 0.80, 0.93, 1, 0.55);
            bk_rrect(cr, 392, 1010, 286, 10, 5);
            cairo_fill(cr);
        }
        cairo_restore(cr);
    }
    const double stud[4][2] = { {423, 875}, {423, 942}, {647, 875}, {647, 942} };
    for (int i = 0; i < 4; i++) {
        bk_dot(cr, "#08326F", stud[i][0], stud[i][1] + 2, 24);
        bk_dot(cr, "#3C93EC", stud[i][0], stud[i][1], 17);
        bk_dot(cr, "#A9D6FF", stud[i][0] - 5, stud[i][1] - 6, 5);
    }

    cairo_restore(cr);
}

/* ------------------------------------------------------ SPIKE Essential hub */

static void bk_draw_essential(cairo_t *cr, int w, int h) {
    cairo_save(cr);
    /* The same design box as the SPIKE Prime hub, so the two cards compare as
     * the hubs do: this one is about two thirds of its height. */
    bk_begin_n(cr, w, h, 5, 179, 0, 257);

    /* the white face */
    bk_fill(cr, "#BDBFC3", 35, 47, 114, 164, 9);
    cairo_save(cr);
    bk_rrect(cr, 35, 44, 114, 164, 9);
    cairo_clip(cr);
    bk_vgrad(cr, "#FBFBFC", "#EEEFF1", 35, 44, 114, 164, 0);
    cairo_restore(cr);

    /* the holes in the four corners */
    const double hole[4][2] = { {48, 57}, {136, 57}, {48, 195}, {136, 195} };
    for (int i = 0; i < 4; i++) {
        bk_dot(cr, "#D3D5D9", hole[i][0], hole[i][1], 6.6);
        bk_dot(cr, "#B4B7BC", hole[i][0], hole[i][1], 4.6);
        bk_dot(cr, "#E7E8EA", hole[i][0] + 0.6, hole[i][1] + 0.8, 3.4);
    }

    /* ports A and B open on the left edge: a notch in the lid, its letter,
     * and a little window in the middle of the inner side */
    const double port_y[2] = { 84, 168 };
    cairo_save(cr);
    bk_rrect(cr, 35, 44, 114, 164, 9);
    cairo_clip(cr);
    for (int i = 0; i < 2; i++) {
        double y = port_y[i];
        bk_fill(cr, "#AEB2B8", 28, y - 18, 31, 36, 7);
        bk_fill(cr, "#FDFDFE", 28, y - 16, 29, 32, 5.5);
        bk_fill(cr, "#AEB2B8", 28, y - 13, 26, 26, 4);
        bk_fill(cr, "#E9EAED", 28, y - 11, 24, 22, 2.5);
        bk_text(cr, "#6F757E", 43, y + 5.5, 16, TRUE, TRUE, i == 0 ? "A" : "B");
        bk_fill(cr, "#AEB2B8", 51, y - 6, 10, 12, 2);
        bk_fill(cr, "#DCE6F2", 52.5, y - 4.5, 7, 9, 1);
    }
    cairo_restore(cr);

    /* the square button, right of centre, with its light beside it */
    bk_fill(cr, "#C3C6CB", 97, 112, 28, 28, 4);
    bk_fill(cr, "#F7F8F9", 98.8, 113.8, 24.4, 24.4, 3);
    bk_fill(cr, "#C9CCD1", 127, 122, 14, 8, 2);
    bk_fill(cr, "#FFFFFF", 128.5, 123.5, 11, 5, 1.5);

    cairo_restore(cr);
}
