#include <algorithm>
#include <cairo/cairo.h>
#include <cmath>
#include <cstdio>
#include <string>
#include <vector>
using namespace std;
using U = unsigned;
double clamp1(double v) { return clamp(v, 0., 1.); }
double sq(double x) { return x * x; }
double g(double x) { return exp(-x * x); }
double ease(double x) {
  x = clamp1(x);
  return x * x * (3 - 2 * x);
}
double noise(int x, int y) {
  U h = U(x) * 134327U + U(y) * 17932837U;
  h = (h ^ (h >> 13)) * 0x9e3779b9U;
  return (h ^ (h >> 14)) % 65536 / 65535.;
}
U rgb(double r, double g, double b) {
  return 0xff000000 | (int(clamp(r, 0., 255.)) << 16) |
         (int(clamp(g, 0., 255.)) << 8) | int(clamp(b, 0., 255.));
}
int W, H;
bool phone;
double w, h, base, scaleF;
cairo_surface_t *frame, *room;
cairo_t *c;
U *pixels(cairo_surface_t *s) { return (U *)cairo_image_surface_get_data(s); }
void color(int col, double a = 1) {
  cairo_set_source_rgba(c, (col >> 16 & 255) / 255., (col >> 8 & 255) / 255.,
                        (col & 255) / 255., a);
}
void oval(double x, double y, double a, double b, int col, double op = 1) {
  if (a <= 0 || b <= 0)
    return;
  cairo_save(c);
  cairo_translate(c, x, y);
  cairo_scale(c, a, b);
  cairo_arc(c, 0, 0, 1, 0, 6.284);
  color(col, op);
  cairo_fill(c);
  cairo_restore(c);
}
const int white = 0xffeee3, red = 0xff3828;
// Sculpted glass. Orthographic height field, normal-dependent studio strips,
// Snell transmission into a veined red core and Fresnel edge reflection.
double depth(double x, double y) {
  double u = (y + 1) / 2;
  if (u <= 0 || u >= 1)
    return 0;
  return sqrt(
      max(0., sq(.64 * pow(sin(pow(u, 1.77) * 3.14159265), .53)) - x * x));
}
cairo_surface_t *jewel() {
  int n = 900;
  auto s = cairo_image_surface_create(CAIRO_FORMAT_ARGB32, n, n);
  for (int j = 0; j < n; j++)
    for (int i = 0; i < n; i++) {
      double x = (i - 450) / 415., y = (j - 450) / 415., z = depth(x, y);
      if (!z)
        continue;
      double a = (depth(x - .001, y) - depth(x + .001, y)) * 500,
             b = (depth(x, y - .001) - depth(x, y + .001)) * 500;
      double nz = 1 / sqrt(1 + a * a + b * b), nx = a * nz, ny = b * nz;
      double k = (sqrt(1 - (1 - nz * nz) / 2.22) - nz / 1.49) * z * 1.9;
      double u = x - k * nx, v = y - k * ny, fr = pow(1 - nz, 3);
      double vein = sin(11 * u + 5 * v + sin(v * 9) + sin(14 * v - 5 * u) * .3);
      double f = sin(17 * v + 9 * u + vein * 3 + sin(u * 24));
      double flame = pow(.5 + .5 * f, 9);
      double caust = sin(26 * u + 5 * vein + sin(v * 41) + cos(9 * z));
      double strands =
          pow(.5 + .5 * cos(31 * v + 15 * u + 2 * caust + 5 * f), 13);
      double ruby =
          41 + 136 * sq(.5 + .5 * sin(8 * z - 3 * x + 2 * y + vein * .45)) +
          61 * flame + strands * 44 + caust * 8 + 75 * fr +
          130 * g((z - .16) * 23) + 50 * y;
      double lamp = 220 * g((nx + .52) * 29) * g((ny + .52) * 4) +
                    142 * g((nx - .72) * 28) * g((ny + .2) * 3) +
                    210 * g((ny + .78) * 39) * g(nx * 2.4) +
                    190 * g((nz - .23) * 43) * (.6 - .4 * ny) +
                    200 * g((nx + .4) * 14) * g((ny + .6) * 16);
      lamp += 19 * strands + 75 * g((nx + .5) * 6) * g((ny + .5) * 4) +
              90 * g((z - .08) * 48);
      double spark = 100 * flame * g((z - .31) * 9);
      pixels(s)[j * n + i] =
          rgb(ruby + lamp + spark,
              lamp * .94 + spark * .22 + max(0., ruby - 145) * .17,
              lamp * .85 + spark * .14 + max(0., ruby - 145) * .11);
    }
  cairo_surface_mark_dirty(s);
  auto save = c;
  c = cairo_create(s);
  for (int k = 0; k < 650; k++) {
    double x = noise(k, 3) * 900, y = noise(k, 4) * 900,
           r = pow(noise(k, 6), 6) * 5 + .4;
    if (depth((x - 450) / 415., (y - 450) / 415.) < .13)
      continue;
    oval(x, y, r, r, 0x2b0000, .48);
    oval(x + .1 * r, y - .25 * r, .89 * r, .8 * r, 0xff3119, .33);
    oval(x - .4 * r, y - .6 * r, .33 * r, .2 * r, white, .87);
  }
  cairo_destroy(c);
  c = save;
  return s;
}
int N;
double factor;
double lane(int i) {
  return w * (.5 + (i - (N - 1) * .5) * (N == 5 ? .186 : .93 / N));
}
double top() { return phone ? 195 : 116; }
double bottom() { return base - 10; }
double pathX(int i, double t) {
  double a = i - (N - 1) * .5;
  return w * .5 + (lane(i) - w * .5) * (.32 + .68 * ease(t)) +
         (phone ? 12 : 37) * factor * sin(6 * t + a * .8) * (1 - t);
}
struct Cell {
  int ix;
  U clear, wet;
  int lane;
  double t;
};
vector<Cell> tubes;
// Shade the room and both states of each glass tube at triple resolution.
void plates() {
  room = cairo_image_surface_create(CAIRO_FORMAT_ARGB32, W, H);
  for (int j = 0; j < H; j++)
    for (int i = 0; i < W; i++) {
      double x = i / scaleF, y = j / scaleF, X = x / w - .5, Y = y / h;
      double silk = sin(X * 37 + sin(Y * 6) * 1.6 + sin(X * 13 + Y * 3));
      double r = 4 + g(X * 3) * g((Y - .35) * 3) *
                         (23 + 14 * silk + 16 * pow(.5 + .5 * silk, 7));
      double dust = noise(i, j) * 6;
      double mist = g((Y - .43) * 4) * g(X * 2.2);
      r += mist *
           (18 + 10 * sin(30 * X + Y * 6 + sin(57 * X)) * sin(X * 41 - Y * 8));
      if (noise(i, j) > .99963)
        dust += noise(j, i) * 95 * mist;
      double shine = 0;
      if (y > base - 140) {
        double t = (y - base) / h, p = noise(i / 27, j / 3);
        double rip = sin(800 * t + 4 * sin(X * 12 + t * 23) + p) * .5 + .5;
        shine = (12 + 60 * rip * rip + 90 * pow(p, 7)) * g((t - .025) * 14) *
                g(X * 2.6) * noise(i / 6, j / 3);
        double band = sin(390 * t + 3 * sin(X * 32 + 4 * t) +
                          sin(X * 90 + t * 87) + noise(i / 21, j / 3) * .9);
        shine += pow(abs(band), 8) * (20 + 140 * g(X * 5)) *
                 g((t + .021) * 11) * (.25 + .75 * p);
        shine *= 1 - .71 * ease((y - base - 9) / 42);
        r += shine;
      }
      pixels(room)[j * W + i] =
          rgb(r + dust, 2 + dust + shine * .06, 4 + dust + shine * .055);
    }
  cairo_surface_mark_dirty(room);
  for (int i = 0; i < N; i++)
    for (int j = int(top() * scaleF); j < bottom() * scaleF; j++) {
      double t = (j / scaleF - top()) / (bottom() - top()), cx = pathX(i, t),
             radius = factor * w * (.012 + .039 * t);
      for (int ix = int((cx - radius) * scaleF); ix <= (cx + radius) * scaleF;
           ix++) {
        double u = (ix / scaleF - cx) / radius;
        if (abs(u) > 1)
          continue;
        double q = sqrt(1 - u * u), edge = pow(1 - q, 2),
               light = 250 * g((u + .79 + .06 * sin(t * 12)) * 57) +
                       127 * g((u - .89) * 78) + 130 * g((abs(u) - .99) * 150) +
                       52 * g((u + .65) * 10);
        double rip =
            sin(q * 13 + t * 24 + sin(t * 33 + u * 2) + sin(t * 8) * 4);
        double a = 33 + edge * 145 + 8 * rip + 18 * g((u - .63) * 10),
               b = 6 + 132 * sq(u) + 73 * rip + 80 * g((q - .75) * 14) +
                   45 * sin(t * 16 + i);
        double swirl = sin(14 * u + t * 38 + 3 * rip + sin(70 * t + 4 * u));
        light += 80 * g((u - .66 - .11 * rip) * 24) +
                 44 * g((u + .46 + .17 * swirl) * 33) + 35 * g((u + .88) * 9);
        b += 32 * swirl + 25 * sin(t * 81 + u * 4);
        U empty = rgb(a + light, 9 + light * .8 + a * .08,
                      11 + light * .75 + a * .07);
        U full = abs(u) > .9
                     ? empty
                     : rgb(b + light + 55, light * .83 + max(0., b - 130) * .18,
                           light * .78 + 9);
        tubes.push_back({j * W + ix, empty, full, i, t});
      }
    }
}
void lens(double x, double y, double r, double ry, bool wet) {
  oval(x, y, r, ry, 0xffc8b0, .64);
  oval(x, y + 1, r * .98, ry * .95, 0x160509);
  oval(x, y, r * .93, ry * .84, wet ? 0xfc180a : 0x4c2020);
  oval(x, y - 1, r * .88, ry * .72, wet ? 0x9a0000 : 0x130c0c);
  oval(x - r * .24, y - ry * .53, r * .46, ry * .075, white, .85);
  oval(x + r * .31, y + ry * .65, r * .32, ry * .05, red);
}
// Ripple the lower part of each layer into the floor.
void reflect() {
  cairo_surface_flush(frame);
  auto p = pixels(frame);
  int y0 = base * scaleF;
  for (int j = y0 + 1; j < H; j++) {
    int d = j - y0;
    double fade = .9 * g(d / (.125 * H));
    int sy = y0 - int(d * 1.4) - 1;
    for (int x = 0; x < W; x++) {
      int dx =
          (noise(x / 33, j) - .5) * (8 + .3 * d) + 5 * (noise(x / 6, j) - .5);
      int k = j * W + x;
      U f = p[k], s = p[sy * W + clamp(x + dx, 0, W - 1)];
      double a = fade * (.39 + .87 * noise(x / 4, j));
      p[k] = rgb((f >> 16 & 255) + a * (s >> 16 & 255),
                 (f >> 8 & 255) + .5 * a * (s >> 8 & 255),
                 (f & 255) + .5 * a * (s & 255));
    }
  }
  cairo_surface_mark_dirty(frame);
}
int main(int argc, char **argv) {
  if (argc != 2)
    return 2;
  N = atoi(argv[1]);
  if (N < 1 || N > 8)
    return 2;
  if (N == 5) {
    auto s = jewel();
    if (cairo_surface_write_to_png(s, "drop.png"))
      return 1;
    cairo_surface_destroy(s);
  }
  factor = min(3.5, 5. / N);

  for (int n = 0; n < 2; n++) {
    if (n && N > 5)
      break;
    phone = n;
    w = n ? 600 : 1280;
    h = n ? 1080 : 720;
    base = n ? 850 : 490;
    scaleF = 3;
    W = w * 3;
    H = h * 3;
    tubes.clear();
    plates();
    frame = cairo_image_surface_create(CAIRO_FORMAT_ARGB32, W, H);
    c = cairo_create(frame);
    cairo_scale(c, 3, 3);
    for (int i = -1; i < N; i++) {
      cairo_save(c);
      cairo_identity_matrix(c);
      cairo_set_source_surface(c, room, 0, 0);
      cairo_paint(c);
      cairo_restore(c);
      cairo_surface_flush(frame);
      for (auto &v : tubes)
        pixels(frame)[v.ix] = v.lane == i ? v.wet : v.clear;
      cairo_surface_mark_dirty(frame);
      for (int j = 0; j < N; j++) {
        lens(pathX(j, 0), top(), w * .012 * factor, 5, false);
        lens(lane(j), bottom(), w * .052 * factor, (n ? 9 : 15) * sqrt(factor),
             j == i);
      }
      reflect();
      if (i < 0)
        cairo_surface_write_to_png(frame, n ? "n0.png" : "w0.png");
      else {
        auto img = cairo_image_surface_create(CAIRO_FORMAT_ARGB32, W, H);
        for (auto &v : tubes)
          if (v.lane == i)
            pixels(img)[v.ix] = pixels(frame)[v.ix];
        for (int y = (bottom() - 1) * 3; y < H; y++)
          for (int x = (lane(i) - w * .085 * factor) * 3;
               x < (lane(i) + w * .085 * factor) * 3; x++)
            pixels(img)[y * W + x] = pixels(frame)[y * W + x];
        cairo_surface_mark_dirty(img);
        cairo_surface_write_to_png(
            img, ((n ? "n" : "w") + to_string(i + 1) + ".png").c_str());
        cairo_surface_destroy(img);
      }
    }
    cairo_destroy(c);
    cairo_surface_destroy(frame);
    cairo_surface_destroy(room);
  }
}
