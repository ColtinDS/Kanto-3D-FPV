/* First-person field camera. Game code owns the player position. */
#define CX 120
#define CY 80
#define FOCAL 85
#define FAC 1024
#define FRAME_BYTES (CX * CY)
#define GROUND_TILES 0x06008700
#define VIEW_MAP 0x0600d800
#define WORLD ((const struct MapHeader *)RAM_gMapHeader)
// Menu returns can split the heap around the game's window buffers.
#define SCENE_BYTES 0x10400
#define SHOT_BYTES 0x3c00
#define TILE_N 208
#define GATE_BANDS 6
#define INV_N 768
// 0..115 live textures, 116..119 terrain classes or indoor TV, 120..126 cliffs, 127..134 prop sides, 135..182 billboards,
// 183..198 sky, 199..202 height and style lookup, 203..207 siding, 208..213 gate faces.
#define CACHE_N 116
static struct Shot *SHOT;
struct Shot {
    u32 pixels[FRAME_BYTES / 4];
    u32 code[PAINT_WORDS];
    u16 oam[512];
    u16 depth[CX];
    u16 held[512];
    u16 sky[16];
    s16 fallback[16];
    u8 wide[16], tall[16];
    u32 staged[16];
    struct Direction {
        int dx, dy, ax, ay;
    } rays[CX];
    u32 rayKey, buildingKey;
    u8 *art[4][15];
    u16 reservedTable[128]; // Preserve the tested shot offsets.
    u32 usedRows[CACHE_N];
    u32 face[16];
};
struct Camera3 {
    const struct Layout *layout;
    u16 where, gate;
    u16 id[TILE_N];
    u8 slot[1024], tex[TILE_N + GATE_BANDS][256];
    u32 next;
    // Ray cutoff is 280 pixels. Allow for the last crossing and
    // 32 pixels of ridge depth. Reuse the former high entries for gates.
    u16 inv[INV_N];
    s32 x, y, dx, dy, eye, horizon;
    u32 angle;
    u16 step;
    u16 col;
    int reserved[2];
    u16 shown;
    u8 choice, inside;
    int realX, realY;
    int centerX, centerY;
    u16 grid[4096];
    int count;
    struct House house[24];
    s16 pierX, pierY;
};
typedef char shot_memory[sizeof(struct Shot) <= SHOT_BYTES ? 1 : -1];
typedef char scene_memory[sizeof(struct Camera3) <= SCENE_BYTES ? 1 : -1];
static struct Camera3 *sc;
static u8 wanted, visible, complete, debounce, turning;
static u16 look, desired;
static __attribute__((noinline)) int abs_i(int v) {
    return v < 0 ? -v : v;
}
static __attribute__((noinline)) int clamp(int v, int low, int high) {
    return v < low ? low : v > high ? high : v;
}
static __attribute__((noinline)) const struct Tileset *bank(int m) {
    return sc->layout->tilesets[m >= 640];
}
static __attribute__((noinline)) int index_of(int m) {
    return m >= 640 ? m - 640 : m;
}
/* Lazily expand a metatile to a linear texture using the live VRAM tiles,
 * flips, palette banks and the original two layers. */
static __attribute__((noinline)) int tex(u32 m) {
    struct Camera3 *s = sc;
    int n = s->slot[m];
    if (n)
        return n;
    n = s->next;
    s->next = n + 1 < CACHE_N ? n + 1 : (s->inside ? 3 : 9);
    if (s->slot[s->id[n]] == n + 1) {
        s->slot[s->id[n]] = 0;
        // A texture may be reused in several rows. Check only rows
        // which reference that slot, including the other 32-row half.
        u32 rows = SHOT->usedRows[n];
        SHOT->usedRows[n] = 0;
        for (int y = 0; rows; y++, rows >>= 1)
            if (rows & 1) {
                u16 *line = s->grid + y * 64;
                for (int k = 0; k < 64; k++) {
                    if ((line[k] & 255) == n + 1)
                        line[k] = 0;
                    if ((line[k + 2048] & 255) == n + 1)
                        line[k + 2048] = 0;
                }
            }
    }
    s->id[n] = m;
    s->slot[m] = n + 1;
    u8 *out = s->tex[n];
    const u16 *p = bank(m)->metatiles + index_of(m) * 8;
    u32 row[16];
    for (int i = 0; i < 4; i++) {
        u32 a = p[i], b = p[i + 4];
        ((PaintFn)SHOT->code)((u32 *)(0x6000000 + 32 * (a & 1023)),
                              (u32 *)(0x6000000 + 32 * (b & 1023)), a | (b << 16), row);
        u32 *o = (u32 *)out + (i & 1) * 2 + (i >> 1) * 32;
        for (int k = 0; k < 8; k++, o += 4) {
            o[0] = row[2 * k];
            o[1] = row[2 * k + 1];
        }
    }
    if (m == 13 && !s->inside)
        for (int i = 0; i < 256; i++) {
            int c = out[i];
            out[i] = c >= 13 ? 4 : c == 12 ? 1 : c == 3 ? 2 : 3;
        }
    return n + 1;
}
/* A facade belongs to a placed structure, never to a global tile ID.
 * The middle, left corner, right corner and side each get a height code.
 * The live map still decides whether the player may enter a cell. */
#define FORMS ((u8 *)sc->tex[199])
#define MATERIALS ((u8 *)sc->tex[203])
struct Connection {
    u32 direction;
    int offset;
    u8 group, map;
    u16 pad;
};
struct Links {
    int count;
    const struct Connection *links;
};
static const struct MapHeader *neighbor(const struct Connection *c) {
    const struct MapHeader *const *const *groups =
        (const struct MapHeader *const *const *)ROM_gMapGroups;
    return groups[c->group][c->map];
}
static __attribute__((noinline)) int row_kind(const struct Layout *l, int x, int y) {
    return l->map[y * l->width + x] & 1023;
}
static __attribute__((noinline)) void wall_profile(const struct Layout *l, int id, int x, int y, int rows, int height,
                         int door, int center) {
    const u16 *p = l->map + y * l->width + x;
    int gym = door == 0x15b;
    const u8 *wall = sc->tex[tex(p[gym ? -l->width : 0] & 1023) - 1];
    const u8 *roof = sc->tex[tex(p[1 - (rows - 2) * l->width] & 1023) - 1];
    const u8 *trim = sc->tex[tex(p[1 - (rows - 3) * l->width] & 1023) - 1];
    int eave = rows == 4 ? 23 : 32;
    for (int i = 0; i < 80; i++) {
        int c = wall[door == 0x2a3 ? 11 * 16 + 5 : 8 * 16 + 5];
        if (door != 0x2a3 && door != 0x2ac && (i & 7) == 6)
            c = wall[10 * 16 + 6];
        if (i < 4)
            c = wall[16 * (15 - i) + 7];
        else if (i >= eave + 4)
            c = roof[((i & 7) == 5 ? 3 : 6) * 16 + 8];
        else if (i >= eave)
            c = door == 0x2a3 ? roof[3 * 16 + 7] : trim[15 * 16 + 6];
        else if (i >= eave - 2)
            c = wall[14 * 16 + 7];
        else if (door == 0x2ac && (i & 7) == 0)
            c = wall[8 * 16 + 7];
        if (door == 0x62) {
            // The common front door belongs to two distinct prefabs.
            // Sample the active facade palettes for shaded metal and tile.
            int base = center ? 0x20 : 0x30;
            eave = center ? 32 : 25;
            c = i == 0 || i == eave ? 0x27
                : i < 4             ? 0x25
                : i < 7             ? 0x24
                : i < eave - 4      ? ((i & 7) == 5 ? 0x23 : 0x22)
                : i < eave          ? 0x24
                : i < eave + 3      ? 0x27
                : i < eave + 6      ? base + 13
                : i >= height - 2   ? base + 5
                                    : base + (((i - eave) & 7) == 0 ? 13 : 12);
        } else if (i >= height - 2)
            c = wall[14 * 16 + 7];
        int off = (i >> 4) * 256 + ((15 - i) & 15) * 16;
        MATERIALS[off + id] = c;
        MATERIALS[off] = 0x27;
    }
}
static __attribute__((noinline)) void buildings(void) {
    // Codes 0..14 belong to billboards, and 15,19,31,47,63 to terrain.
    fill32(FORMS, 0, 1024);
    for (int n = 15; n < 64; n++)
        for (int u = 0; u < 16; u++)
            FORMS[n * 16 + u] = n;
    for (int u = 0; u < 16; u++)
        FORMS[29 * 16 + u] = FORMS[30 * 16 + u] = 40;
    // Eight-pixel steps for low furniture, gate counters and rock ledges.
    fill32(FORMS + 18 * 16, 0x08080808, 16);
    sc->count = 0;
    sc->pierX = sc->pierY = -100;
    if (sc->inside || WORLD->type > 3)
        return;
    // Metatile at the door, offset from west, width, total rows, empty
    // pixels above the roof ridge on the top (usually walkable) tile.
    static const struct Shape {
        u16 door;
        u8 left, w, rows, cut;
    } shapes[] = {
        {0x2a3, 1, 5, 5, 8},  {0x2ac, 3, 7, 5, 8}, {0x15b, 3, 6, 5, 1}, {0x62, 2, 4, 4, 2},
        {0x299, 1, 5, 4, 8},  {0x2a2, 2, 5, 4, 8}, {0x2bf, 2, 6, 4, 8}, {0x297, 1, 5, 4, 8},
        {0x29a, 1, 5, 4, 8},  {0x30c, 1, 5, 4, 8}, {0x2b9, 1, 4, 4, 9}, {0x29b, 2, 5, 4, 1},
        {0x2eb, 3, 7, 5, 1},  {0x2d2, 2, 6, 4, 1}, {0x2ce, 1, 5, 4, 1}, {0x298, 2, 7, 4, 8},
        {0x29e, 1, 4, 4, 10}, {0x294, 2, 4, 5, 1}, {0x3d, 3, 7, 5, 1},  {0x2ad, 3, 7, 4, 1},
        {0x284, 1, 4, 5, 8},  {0x2bc, 4, 9, 5, 1}};
    u8 used[3 * (sizeof shapes / sizeof shapes[0]) + 1];
    for (u32 k = 0; k < sizeof used; k++)
        used[k] = 0;
    int styles = 0;
    const struct Layout *main = WORLD->layout;
    const struct Links *links = WORLD->connections;
    for (int part = -1; part < (links ? links->count : 0); part++) {
        int ox = 0, oy = 0;
        const struct MapHeader *header = WORLD;
        if (part >= 0) {
            const struct Connection *c = links->links + part;
            header = neighbor(c);
            const struct Layout *other = header->layout;
            if (other->tilesets[1] != main->tilesets[1])
                continue;
            int dir = c->direction;
            if (dir < 1 || dir > 4)
                continue;
            ox = dir < 3 ? c->offset : dir == 3 ? -other->width : main->width;
            oy = dir > 2 ? c->offset : dir == 2 ? -other->height : main->height;
        }
        const struct Layout *l = header->layout;
        const struct Events *e = header->events;
        if (!e)
            continue;
        for (int i = 0; i < e->doors && sc->count < 24; i++) {
            int x = e->door[i].x, y = e->door[i].y;
            if ((u32)y >= (u32)l->height || (u32)x >= (u32)l->width)
                continue;
            int m = row_kind(l, x, y);
            int behavior = bank(m)->attributes[index_of(m)] & 255;
            if (behavior != 0x69) {
                // A ferry terminal is entered from the pier behind it.
                // One Island's terminal straddles the Treasure Beach seam.
                if (behavior == 0x65 && (m == 0x2b5 || m == 0x2f9 || m == 0x2e4) &&
                    (u32)(l->tilesets[1]) >= ROM_gTileset_SeviiIslands123 &&
                    (u32)(l->tilesets[1]) <= ROM_gTileset_SeviiIslands67 && x + ox >= -7 &&
                    x + ox < main->width + 7 && y + oy >= -12 && y + oy < main->height + 7) {
                    sc->pierX = x + ox + 7;
                    sc->pierY = y + oy + 7;
                    for (int j = 0; j < 2; j++) {
                        FORMS[16 + j] = 9 + j;
                        for (int u = 0; u < 16; u++)
                            FORMS[(16 + j) * 16 + u] = 78;
                    }
                    for (int i = 0; i < 80; i++) {
                        int k = (i >> 4) * 256 + ((15 - i) & 15) * 16 + 9;
                        int c = i < 3          ? 0x37
                                : i < 6        ? 0x35
                                : i < 24       ? ((i & 7) == 6 ? 0x34 : 0x32)
                                : i < 28       ? 0x23
                                : i < 32       ? 0x27
                                : i < 36       ? 0x2e
                                : i >= 76      ? 0x25
                                : (i & 7) == 5 ? 0x2b
                                               : 0x2c;
                        MATERIALS[k] = c;
                        int door = i < 2    ? 0x25
                                   : i < 5  ? 0x35
                                   : i < 8  ? 0x34
                                   : i < 20 ? ((i & 7) == 4 ? 0x32 : 0x33)
                                   : i < 23 ? 0x37
                                   : i < 25 ? 0x35
                                            : c;
                        int stripe = i >= 36 && i < 76;
                        MATERIALS[k + 1] = door;
                        MATERIALS[k + 2] = stripe ? 0x2a : c;
                        MATERIALS[k + 3] = stripe ? 0x2d : c;
                        MATERIALS[k + 4] = stripe ? 0x2d : i < 23 ? 0x37 : door;
                        MATERIALS[k + 5] = stripe ? 0x2a : i >= 8 && i < 11 ? 0x21 : door;
                    }
                }
                continue;
            }
            for (u32 k = 0; k < sizeof shapes / sizeof shapes[0]; k++) {
                const struct Shape *shape = shapes + k;
                if (m != shape->door)
                    continue;
                int left = x - shape->left, w = shape->w, h = shape->rows, cut = shape->cut;
                int prev = x ? row_kind(l, x - 1, y) : 0;
                int next = x + 1 < l->width ? row_kind(l, x + 1, y) : 0;
                int center = m == 0x62 && prev == 0x61;
                if (center) {
                    w = 5;
                    h = 5;
                    cut = 10;
                }
                // Common doors also appear on narrower gates, terraced
                // buildings, the Safari rest houses and attached gyms.
                if (m == 0x15b) {
                    if (prev == 0x15a) {
                        for (int j = 2; j <= 4 && x + j < l->width; j++)
                            if (row_kind(l, x + j, y) == 0x15e)
                                w = j + 4;
                    } else if (prev == 0x2c3) {
                        left = x - 1;
                        w = 3;
                        h = 4;
                    } else if (prev == 0x2c5 || prev == 0x31b) {
                        left = x - 4;
                        w = 9;
                    } else
                        w = 7;
                }
                if (m == 0x3d) {
                    if (prev == 0x64 || prev == 0x2e5) {
                        left = x - 1;
                        w = 4;
                        h = 4;
                    }
                    if (prev == 7 || prev == 0x3c) {
                        left = x - (prev == 7 ? 3 : 1);
                        w = 5;
                        h = 3;
                    }
                }
                if (m == 0x298) {
                    if (next == 0x2bd)
                        w = 6;
                    if (prev == 0x2fd || prev == 0x2e1) {
                        w = 5;
                        h = prev == 0x2fd ? 5 : 4;
                    }
                }
                if (m == 0x2bf) {
                    if (prev == 0x2c7)
                        h = 5;
                    else {
                        left = x - 1;
                        w = 5;
                    }
                }
                if (m == 0x2d2)
                    h = 5;
                if (m == 0x2ce && prev == 0x29b)
                    left = x - 2;
                // A house crossing the Five Island / Meadow line still
                // has its trim and wall samples on the side with the door.
                if (left < 0 || left + 1 >= l->width || y < h - 2 || (y < h - 1 && !center))
                    break;
                if (part >= 0 && (left + ox + w <= -7 || left + ox >= main->width + 7 ||
                                  y + oy < -7 || y + oy - h + 1 >= main->height + 7))
                    break;
                int index = center ? 0 : 1 + 3 * k + h - 3;
                int code = used[index];
                if (!code) {
                    if (styles >= 8)
                        break;
                    int id = ++styles;
                    // Four adjacent height codes per style, skipping terrain.
                    static const u8 codes[] = {20, 24, 32, 36, 40, 48, 52, 56};
                    code = used[index] = codes[id - 1];
                    int height = h * 16 - cut;
                    wall_profile(l, id, left, y, h, height, m, center);
                    for (int j = 0; j < 4; j++) {
                        // The first 64 bytes double as the side profile table.
                        FORMS[code + j] = id + (j == 3 ? 0 : 16);
                        for (int u = 0; u < 16; u++) {
                            int edge = j == 1 ? u : j == 2 ? 15 - u : 16;
                            int round = m == 0x62 ? 6 : 3;
                            FORMS[(code + j) * 16 + u] = height - (edge < round ? round - edge : 0);
                        }
                    }
                }
                sc->house[sc->count++] =
                    (struct House){left + 7 + ox, y + 7 + oy, w, h, code, center};
                break;
            }
        }
    }
}
static __attribute__((noinline)) int facade(int x, int y, int m, int a) {
    int across = abs_i(x - sc->pierX), back = y - sc->pierY;
    if (across <= 3 && back >= 1 && back <= 5) {
        // Keep the floating moorings separate from the five roof panels.
        if (across == 3)
            return tex(m);
        int up = 5 - back;
        return tex(m) | ((16 + (!across && up == 4)) << 8) | ((up < 4 ? up : 3) << 14);
    }
    for (int i = 0; i < sc->count; i++) {
        const struct House *b = &sc->house[i];
        int j = x - b->x, up = b->y - y;
        if ((u32)j >= b->w || (u32)up >= b->rows)
            continue;
        // Seven Island's Center is flush with row zero. The shared
        // ridge tile is still available in the primary tileset.
        if (up == b->rows - 1) {
            // A walkable cap contributes roof art only to a wall fetch.
            // Bit 14 on a zero-height tile selects plain ground in the ray.
            if (b->center && y < 7)
                return 0x4000 | tex(0x17b + j);
            return 0x4000 | tex(m);
        }
        if (!(a & 0xc00))
            continue;
        int k = up ? 3 : (j == 0 ? 1 : j == b->w - 1 ? 2 : 0);
        return tex(m) | ((b->code + k) << 8) | (up << 14);
    }
    return 0;
}
/* The field buffer includes strips of connected maps. Their secondary
 * tile numbers are local to the other tileset. Keep the primary terrain
 * and use the neighboring shoreline or grass for incompatible tiles. */
static int connected(int x, int y, int a) {
    const struct Layout *l = sc->layout;
    const struct Connection *c;
    const struct Links *links = WORLD->connections;
    x -= 7;
    y -= 7;
    if ((unsigned)x < (unsigned)l->width && (unsigned)y < (unsigned)l->height)
        return a;
    int dir = y < 0 ? 2 : y >= l->height ? 1 : x < 0 ? 3 : 4;
    if (links)
        for (int i = 0; i < links->count; i++) {
            c = links->links + i;
            if (c->direction != (unsigned)dir)
                continue;
            const struct Layout *next = neighbor(c)->layout;
            int t = (dir < 3 ? x : y) - c->offset;
            if ((unsigned)t >= (unsigned)(dir < 3 ? next->width : next->height))
                continue;
            if (next->tilesets[1] == l->tilesets[1])
                return a;
            u32 b = next->tilesets[1]->attributes[(a & 1023) - 640] & 255;
            return b >= 0x10 && b <= 0x1f ? 0x1d9 : 1;
        }
    return edge_tile(l, x + 7, y + 7);
}
static int cell(int x, int y) {
    if (y < 7 && sc->inside && (u32)sc->layout->tilesets[0] == ROM_gTileset_Building)
        return 0;
    const struct VMap *v = VMAP;
    if ((unsigned)x < (unsigned)v->w && (unsigned)y < (unsigned)v->h) {
        int a = v->map[y * v->w + x];
        if ((a & 1023) != 1023)
            return !sc->inside && (a & 1023) >= 640 ? connected(x, y, a) : a;
    }
    int edge = edge_tile(sc->layout, x, y);
    return sc->inside ? edge | 0xc00 : edge;
}
static int solid(int a) {
    if (!(a & 0xc00))
        return 0;
    int m = a & 1023;
    u32 attr = bank(m)->attributes[index_of(m)];
    return !(attr & 0x400) && (attr & 255) - 0x10u >= 16 && (attr & 0xfc) != 0x38;
}
#include "features.h"
#include "scenery.h"
#include "gates.h"
#include "television.h"
/* Heightfield for the live map. Each tile carries a texture number, a
 * height in map pixels and the offset of its lowest front tile. */
static __attribute__((noinline)) int describe(int x, int y) {
    int a = cell(x, y), m = a & 1023;
    int height = 0, foot = y;
    if (sc->gate)
        return gate_room(m, a);
    if (!sc->inside && FEATURES[m] == 6)
        return gate_outside(x, y, m, a);
    // Mt. Moon's void tile can fill the entire screen up close. Use
    // the rock face from this tileset on the exposed boundary only.
    if (m == 0x2f2 && (u32)sc->layout->tilesets[1] == ROM_gTileset_Cave)
        return tex(0x2c4) | (47 << 8);
    if (room()) {
        if (y < 7)
            return tex(0x20);
        if (m == 8)
            return tex(8) | (31 << 8);
        if (m == 0x35)
            return television();
        // Freestanding sets have a painted edge on the floor behind them.
        if (y > 7 && (cell(x, y + 1) & 1023) == 0x35)
            return tex(cell(x - 1, y) & 1023);
        if ((cell(x, y - 1) & 1023) == 0x35) {
            int id = tex(m);
            // Preserve the console/stand on its real tile, at floor level.
            u8 *p = sc->tex[id - 1];
            fill32(p, ((const u32 *)p)[32], 128);
            return id;
        }
    }
    if (!sc->inside) {
        int building = facade(x, y, m, a);
        if (building)
            return building;
        int feature = FEATURES[m];
        if (feature == 4 && ((a & 0xc00) || m == 0x71))
            return 124 | (30 << 8);
        if (feature == 5 && (a & 0xc00))
            return 121 | (29 << 8);
        if (feature == 2)
            return (14 << 8) | tex(1);
        // Jump ledges share a top-down tile with grass or sand. Project
        // the stone band from scenery(), using Mt. Ember's own rock there.
        if (feature == 3 && (a & 0xc00))
            return (m >= 0x363 ? 121 : 125) | (18 << 8);
        int kind = decor(m, x, y);
        if (kind)
            return (kind << 8) | (kind <= 4 ? 7 + (m & 1) : kind <= 6 ? tex(m) : tex(1));
        if (feature == 1 && solid(a))
            return tex(m) | (15 << 8);
        if (m == 14 || m == 15 || (grove() == 1 && (m == 0x288 || m == 0x28a)))
            return tex(1);
    }
    if (solid(a)) {
        // The countertop is horizontal. A clerk can occupy the very
        // next tile, as allowed by the game's counter interaction.
        if (sc->inside && (bank(m)->attributes[index_of(m)] & 255) == 0x80)
            return tex(m);
        if (!sc->inside && (bank(m)->attributes[index_of(m)] & 255) == 0x84)
            return tex(m) | (19 << 8);
        for (int i = 0; i < 3 && solid(cell(x, foot + 1)); i++)
            foot++;
        int num = 1;
        while (num < 4 && solid(cell(x, foot - num)))
            num++;
        height = num * 16 - 1;
    }
    return tex(m) | (height << 8) | ((foot - y) << 14);
}
static int cache_cell(int x, int y) {
    int value = describe(x, y);
    unsigned slot = (value & 255) - 1;
    if (slot < CACHE_N)
        SHOT->usedRows[slot] |= 1u << (y & 31);
    return value;
}
struct Ray {
    int x, y, dx, dy, ax, ay, sx, sy, tx, ty, mid, eye;
    u16 *grid;
    u8 *tex;
    u16 *inv;
    u8 *to;
    int depth;
    int (*load)(int, int);
    int sky, z, side;
    u8 *wall;
    u8 **art, *skyline;
    u32 *pending, *first;
    int roofStep, roofOffset;
    int (*pitch)(struct Ray *, int, int);
};
/* The first camera projects the eave at the hit and the ridge farther
 * back at half pitch. Stretch the source roof between those screen rows.
 * Separate wall and roof increments keep windows and doors vertical. */
static int pitch(struct Ray *p, int distance, int height) {
    int z = (distance + 512) >> 10;
    if (!z)
        z = 1;
    int eave = 32;
    int rise = height - eave;
    int edge = (p->mid << 8) - (eave - p->eye) * p->inv[z];
    int crest = eave + (rise + 1) / 2;
    // A cap often occupies only the lower portion of its map tile.
    // Its transparent margin must not reduce the underlying roof pitch.
    crest += height >= 64 ? 4 : 2;
    int ridge = (p->mid << 8) - (crest - p->eye) * p->inv[z + (height >= 64 ? 32 : 24)];
    int span = edge - ridge;
    if (span < 256 || edge < 0)
        return edge >> 8;
    p->roofStep = divide(rise << 20, span);
    p->roofOffset = (eave << 12) + ((edge * p->roofStep) >> 8);
    return ridge >> 8;
}

extern void ray(struct Ray *p);
#define DOT(c, r) (((c) & 7) * 8 + ((c) >> 3) * 640 + ((r) & 7) + (((r) >> 3) * 64))
static int recip(int x) {
    // Only needed on a turn or a resolution change. The original BIOS
    // quotient avoids a second normalization table and interpolation.
    return x < 32 ? 0x78000 : divide(1 << 24, x);
}
static void column(int c) {
    struct Camera3 *s = sc;
    // Pixel centers on the same pinhole image plane as projected objects.
    // Low-resolution strips cover the same angle as stationary columns.
    struct Direction *d = SHOT->rays + c;
    int dx, dy, ax, ay;
    if (SHOT->rayKey == SHOT->buildingKey) {
        dx = d->dx;
        dy = d->dy;
        ax = d->ax;
        ay = d->ay;
    } else {
        // Exact truncation for all 80 / 120 column centers (Q12).
        int t = 2 * c + 1 - s->step;
        int u = (abs_i(t) * (s->step == 80 ? 37009 : 24673)) >> 12;
        if (t < 0)
            u = -u;
        dx = s->dx - (s->dy * u >> 10);
        dy = s->dy + (s->dx * u >> 10);
        ax = recip(abs_i(dx));
        ay = recip(abs_i(dy));
        d->dx = dx;
        d->dy = dy;
        d->ax = ax;
        d->ay = ay;
    }
    int tx = (ax * (((dx < 0 ? s->x : -s->x) & 16383) >> 3)) >> 11;
    int ty = (ay * (((dy < 0 ? s->y : -s->y) & 16383) >> 3)) >> 11;
    if (!(s->x & 16383) && dx >= 0)
        tx = ax;
    if (!(s->y & 16383) && dy >= 0)
        ty = ay;
    u32 layers[10 * 3];
    int face = ((s->angle + 8192) >> 14) & 3;
    int sx = ((int)s->angle >> 9) + ((2 * c + 1 - s->step) * (s->step == 80 ? 42 : 28) >> 8);
    struct Ray p = {s->x,
                    s->y,
                    dx,
                    dy,
                    ax,
                    ay,
                    dx < 0 ? -1 : 1,
                    dy < 0 ? -1 : 1,
                    tx,
                    ty,
                    s->horizon,
                    s->eye,
                    s->grid,
                    s->tex[0] - 256,
                    s->inv,
                    (u8 *)SHOT->pixels + DOT(c, 79),
                    0x7fffffff,
                    cache_cell,
                    face & 1 ? 0 : 4,
                    0,
                    0,
                    FORMS,
                    SHOT->art[face],
                    s->inside ? SKY : SKY + 32 * (sx & 127),
                    layers,
                    layers,
                    0,
                    0,
                    pitch};
    ray(&p);
    SHOT->depth[c] = p.depth >> 10;
}
