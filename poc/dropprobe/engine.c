/* Drop probe for #1998: a screen that changes all the time while the sequence plays (meters the engine moves, readouts, a lit playhead), list tiles to
 * tap, a momentary button and four knobs for the Q-Links. It outputs silence. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../../wrapper/engine.h"

typedef struct { long moved; int playing, pick, pushes; float knob[4]; } dp_t;

static void *create(const char *d) { (void)d; dp_t *s = calloc(1, sizeof *s); if (s) s->pick = 1; return s; }
static void destroy(void *i) { free(i); }
static void midi(void *i, const uint8_t *m, int n) { (void)i; (void)m; (void)n; }
static float meter(const dp_t *s, int n) {   /* a triangle wave, about 2 s, a different phase per meter */
    long t = (s->moved + (n - 1) * 86) % 690;
    return (t < 345 ? t : 690 - t) * 100.0f / 345.0f;
}
static void set_param(void *i, const char *k, const char *v) {
    dp_t *s = i;
    if (!strcmp(k, "transport")) s->playing = atoi(v);
    else if (!strncmp(k, "knob", 4)) s->knob[(k[4] - '1') & 3] = atof(v);
    else if (!strncmp(k, "pick_", 5) && atof(v) > 0.5) s->pick = atoi(k + 5);
    else if (!strcmp(k, "push") && atof(v) > 0.5) s->pushes++;
}
static int get_param(void *i, const char *k, char *b, int n) {
    dp_t *s = i;
    int step = (int)(s->moved / 43 % 8) + 1;   /* 8 steps of about 125 ms */
    if (!strcmp(k, "display_rev")) return snprintf(b, n, "%ld", s->moved / 17);
    if (!strncmp(k, "knob", 4)) return snprintf(b, n, "%.1f", s->knob[(k[4] - '1') & 3]);
    if (!strncmp(k, "mtr", 3)) return snprintf(b, n, "%.1f", meter(s, atoi(k + 3)));
    if (!strncmp(k, "ro", 2)) return snprintf(b, n, "%ld", s->moved / 34 + atoi(k + 2) * 1000);
    if (!strncmp(k, "step_", 5)) {
        if (strstr(k, "_on")) return snprintf(b, n, "%d", atoi(k + 5) == step);
        return snprintf(b, n, "Step %d", atoi(k + 5));
    }
    if (!strncmp(k, "pick_", 5)) {
        if (strstr(k, "_on")) return snprintf(b, n, "%d", atoi(k + 5) == s->pick);
        return snprintf(b, n, "Pick %d", atoi(k + 5));
    }
    if (!strcmp(k, "pushes")) return snprintf(b, n, "%d", s->pushes);
    return 0;
}
static void render(void *i, int16_t *o, int f) { dp_t *s = i; if (s->playing) s->moved++; memset(o, 0, (size_t)f * 4); }
static const mpc_engine_t ENGINE = { create, destroy, midi, set_param, get_param, render, NULL };
const mpc_engine_t *mpc_engine(void) { return &ENGINE; }
