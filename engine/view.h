/* First-person field camera. Game code owns the player position. */
#define CX 120
#define CY 80
#define FOCAL 85
#define EYE_HEIGHT 11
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
// 183..198 sky, 199..202 height and style lookup, 203..207 siding, 208..213 wall/door bands.
// Indoors, reuse 116..118 for the TV, 119..126 for steps, 127 for the lower
// landing, 128..131 for the terminal and 134 for the edge of a table.
// Indoor props use 135..142 and other indoor props 147..182. The room rules use 143..146.
// On Route 23 the three wall panels start at 131, 175 and 203.
#define CACHE_N 116
static struct Shot *SHOT;
struct Shot {
    u16 sky[16];
    s16 fallback[16];
    u8 wide[16], tall[16];
    u32 staged[16];
    u32 rayKey, buildingKey;
    u8 *art[4][15];
    u16 reservedTable[128];
    u32 face[16];
    u32 usedRows[CACHE_N];
    u16 oam[512];
    struct Direction {
        int dx, dy, ax, ay;
    } rays[CX];
    u16 depth[CX];
    u16 held[512];
    u32 code[PAINT_WORDS], reservedPaint[84 - PAINT_WORDS]; // Keep the frame offset stable.
    u32 pixels[FRAME_BYTES / 4];
};
struct Camera3 {
    const struct Layout *layout;
    u16 where, gate;
    u8 inside, secondary, room, grove;
    s32 x, y, dx, dy, eye, horizon;
    u32 angle;
    u16 step;
    u16 col;
    int occluderHeight, dirty;
    u16 shown;
    u8 choice, _pad;
    int realX, realY;
    int centerX, centerY;
    int count;
    u32 next;
    s16 pierX, pierY;
    // Only the 116 live texture slots require reverse lookup. Keep the
    // remaining space for alignment with the slot and texture buffers.
    u16 id[CACHE_N], reservedIds[170 - CACHE_N];
    u8 slot[1024], tex[TILE_N + GATE_BANDS][256];
    u32 reservedCache;
    // Ray cutoff is 280 pixels. Allow for the last crossing and
    // 32 pixels of ridge depth. Reuse the former high entries for gates.
    u16 inv[INV_N];
    u8 reservedGrid[60];
    u16 grid[4096];
    int reservedHouses;
    struct House house[24];
};
typedef char shot_memory[sizeof(struct Shot) <= SHOT_BYTES ? 1 : -1];
typedef char scene_memory[sizeof(struct Camera3) <= SCENE_BYTES ? 1 : -1];
static struct Camera3 *sc;
static u8 wanted, visible, complete, debounce;
static s8 turning;
static u16 look, desired;
static inline __attribute__((always_inline)) int abs_i(int v) {
    return v < 0 ? -v : v;
}
static inline __attribute__((always_inline)) int clamp(int v, int low, int high) {
    return v < low ? low : v > high ? high : v;
}
// tiles.inc reads both banks through one shared index calculation.
typedef char tile_offsets[__builtin_offsetof(struct Camera3, layout) == 0 &&
                          __builtin_offsetof(struct Layout, tilesets) == 16 &&
                          __builtin_offsetof(struct Tileset, metatiles) == 12 &&
                          __builtin_offsetof(struct Tileset, attributes) == 20 &&
                          PRIMARY_TILES == 640 ? 1 : -1];
__asm__(".include \"engine/tiles.inc\"");
extern __attribute__((pure)) u32 attributes(int m);
extern __attribute__((pure)) int behavior(int m);
extern __attribute__((pure)) const u16 *layers(int m);
#define BACKGROUND_ONLY 1024
#define FOREGROUND_ONLY 2048
/* Lazily expand a metatile to a linear texture using the live VRAM tiles,
 * flips, palette banks and the original two layers. */
static __attribute__((noinline)) int tex(u32 m) {
    struct Camera3 *s = sc;
    int layer = m >> 10;
    m &= 1023;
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
    const u16 *p = layers(m);
    // Decode straight into each 8x8 quadrant at the final 16-byte stride.
    for (int i = 0; i < 4; i++) {
        u32 a = layer == 2 ? 0 : p[i], b = layer == 1 ? 0 : p[i + 4];
        ((PaintFn)SHOT->code)((u32 *)(0x6000000 + 32 * (a & 1023)),
                              (u32 *)(0x6000000 + 32 * (b & 1023)), a | (b << 16),
                              (u32 *)out + (i & 1) * 2 + (i >> 1) * 32);
    }
    // The checkout tile includes four rows of blue floor below the
    // register. Continue the counter front under the status lights.
    if (m == 0x29d && s->secondary == 39)
        copy32(out + 192, s->tex[134] + 192, 64);
    if (m == 13 && !s->inside)
        for (int i = 0; i < 256; i++) {
            int c = out[i];
            out[i] = c >= 13 ? 4 : c == 12 ? 1 : c == 3 ? 2 : 3;
        }
    return n + 1;
}
static __attribute__((noinline, used)) u8 *texture(int m) {
    return sc->tex[tex(m) - 1];
}
/* The placement table describes visual surfaces only.
 * The live map still decides whether the player may enter a cell. */
#define FEATURES ((u8 *)sc->tex + 116 * 256)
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
#include "sites.h"
static __attribute__((noinline, cold)) void buildings(void) {
    fill32(FORMS, 0, 1024);
    for (int n = 15 * 16; n < 1024; n++)
        FORMS[n] = n >> 4;
    static const u8 heights[][2] __attribute__((section(".data.heights"))) = {
        {27, 55}, {23, 5}, {18, 8}, {20, 8}, {24, 32}, {25, 31}, {26, 31}, {28, 144}, {29, 87}, {30, 20}, {44, 110}, {45, 4}, {59, 21}};
    for (u32 i = 0; i < sizeof heights / 2; i++)
        for (int j = 0; j < 16; j++)
            FORMS[16 * heights[i][0] + j] = heights[i][1];
    sc->count = 0;
    sc->pierX = sc->pierY = -100;
    if (WORLD->type > 3)
        return;
    // Group 3 contains the towns, routes and islands. Group 1 owns
    // the four Safari Zone areas, numbered 63 to 66 (143 to 146 here).
    int group = sc->where & 255, map = sc->where >> 8;
    int area = group == 3 ? map : group == 1 ? map + 80 : -1;
    // Each area stores a byte length, followed by compact or extended sites.
    const u8 *entry = sites;
    for (unsigned i = 0; i < sizeof areas; i += 2) {
        const u8 *end = entry + areas[i + 1];
        if (areas[i] != area) {
            entry = end;
            continue;
        }
        int k = 0;
        for (; entry < end; k++) {
            int a = *entry++, b1 = *entry++;
            int x = a & 63, y = b1 & 63, index = (a >> 6) + ((b1 >> 6) << 2);
            if (b1 >= 192) {
                x = a & 127;
                y |= (a >> 1) & 64;
                index = *entry++;
            }
            const u8 *b = shapes + 3 * index;
            int h = b[1];
            // 44 is the museum, 45 is the cushion and 47 is terrain.
            int code = k < 12 ? 32 + k : k == 12 ? 46 : k + 35;
            sc->house[k] = (struct House){x, y, b[0] & 15, (h + 15) >> 4, code, h == 70};
            FORMS[code] = x + (b[2] & 15);
            FORMS[64 + code] = y;
            FORMS[128 + code] = b[2] >> 4;
            FORMS[176 + code] = b[0] >> 4 ? x + (b[0] >> 4) - 1 : 255;
            fill32(FORMS + 16 * code, h * 0x01010101u, 16);
        }
        sc->count = k;
        break;
    }

    // Ferry terminals use a separate shaded profile for metal ribs.
    // Treasure Beach shares the southern end of One Island's pier.
    static const struct Port {
        u16 layout;
        s8 x, y;
    } ports[] __attribute__((section(".sites_a"))) = {
        {343, 9, 16}, {342, 15, 24}, {230, 12, 18}, {231, 10, 8}, {233, 10, 28},
        {234, 12, 14}, {235, 16, 13}, {236, 11, 23}, {241, 12, 13}, {238, 12, -2}};
    for (unsigned i = 0; i < sizeof ports / sizeof ports[0]; i++)
        if (ports[i].layout == WORLD->layoutId) {
            sc->pierX = ports[i].x + 7;
            sc->pierY = ports[i].y + 7;
        }
    if (sc->pierX == -100)
        return;
    FORMS[16] = 9;
    FORMS[17] = 10;
    fill32(FORMS + 256, 0x4e4e4e4e, 32);
    // Side and entrance colors below the ribbed canopy. Each row
    // replaces two independent chains of per-pixel height tests.
    static const u8 lower[][2] __attribute__((section(".sites_b"))) = {
        {55,37},{55,37},{55,53},{53,53},{53,53},{53,52},{52,52},{50,52},
        {50,51},{50,51},{50,51},{50,51},{50,50},{50,51},{52,51},{50,51},
        {50,51},{50,51},{50,51},{50,51},{50,55},{50,55},{52,55},{50,53},
        {35,53},{35,35},{35,35},{35,35},{39,39},{39,39},{39,39},{39,39},
        {46,46},{46,46},{46,46},{46,46}};
    for (int i = 0; i < 80; i++) {
        int k = ((i ^ 15) << 4) + 9;
        int c = i < 36 ? lower[i][0] : i >= 76 ? 0x25 : (i & 7) == 5 ? 0x2b : 0x2c;
        MATERIALS[k] = c;
        int stripe = i >= 36 && i < 76;
        int door = i < 36 ? lower[i][1] : c;
        MATERIALS[k + 1] = door;
        MATERIALS[k + 2] = stripe ? 0x2a : c;
        MATERIALS[k + 3] = stripe ? 0x2d : c;
        MATERIALS[k + 4] = stripe ? 0x2d : i < 23 ? 0x37 : door;
        MATERIALS[k + 5] = stripe ? 0x2a : i >= 8 && i < 11 ? 0x21 : door;
    }
}
static __attribute__((noinline, minsize)) int facade(int x, int y, int m, int a) {
    int across = abs_i(x - sc->pierX), back = y - sc->pierY;
    if (across <= 3 && (unsigned)(back - 1) < 5) {
        // Keep the floating moorings separate from the five roof panels.
        if (across == 3)
            return tex(m);
        int up = 5 - back;
        return tex(m) | ((16 + (!across && up == 4)) << 8) | ((up < 4 ? up : 3) << 14);
    }
    const struct House *b = sc->house;
    for (int i = sc->count; i; --i, ++b) {
        int j = x - b->x, up = b->y - y;
        if ((u32)j >= b->w || (u32)up >= b->rows)
            continue;
        if (b->center && y < 7)
            return 0x4000 | tex(0x17b + j);
        if (up && !(a & 0xc00))
            return (FEATURES[m] == 23 ? 0x8000 : 0x4000) | tex(m);
        // A crown can cover the base of a real wall in the overhead map.
        return tex(m | (FEATURES[m] == 8 ? BACKGROUND_ONLY : 0)) | (b->code << 8);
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
    struct Camera3 *cam = sc;
    if (y < 7 && cam->inside && (u32)cam->layout->tilesets[0] == ROM_gTileset_Building)
        return 0;
    const struct VMap *v = VMAP;
    if ((unsigned)x < (unsigned)v->w && (unsigned)y < (unsigned)v->h) {
        int a = v->map[y * v->w + x];
        if ((a & 1023) != 1023)
            return !cam->inside && (a & 1023) >= 640 ? connected(x, y, a) : a;
    }
    int edge = edge_tile(cam->layout, x, y);
    return cam->inside ? edge | 0xc00 : edge;
}
#define league() (sc->secondary == 30)
#include "features.h"
static __attribute__((noinline, cold)) int solid(int a) {
    if (!(a & 0xc00))
        return 0;
    int m = a & 1023;
    // Tile 8 is black space outside an indoor room. It has its own
    // panel and must never become another object's top or bottom band.
    // A League plinth occupies its own cell in front of the column.
    if (m == 8 || (!sc->inside && FEATURES[m] == 20))
        return 0;
    // Keep loose objects out of adjacent wall and window bands.
    if ((sc->secondary == 129 || sc->secondary == 147) && FITTINGS[m])
        return 0;
    u32 attr = attributes(m);
    return !(attr & 0x400) && (attr & 255) - 0x10u >= 16 && (attr & 0xfc) != 0x38;
}
#include "scenery.h"
#define center_room() (sc->secondary == 42)
#include "gates.h"
#include "television.h"
#include "interiors.h"
static __attribute__((noinline, minsize)) int cave(int y, int a, int m) {
    int id = WORLD->layoutId;
    // Project only the wall behind a threshold. The same tile IDs
    // in Seafoam and the spa border pools instead of passages.
    if (m == 0x2c9 || (m == 0x319 && id == 341) ||
        (m == 0x28c && id != 159 && id != 383) ||
        ((unsigned)(id - 321) < 14 && (unsigned)(m - 0x309) < 2))
        return PANEL(4);
    if (m == 0x294)
        return tex(0x2d9);
    if (m == 0x137 && id == 293 && sc->centerY > y)
        return tex(m) | (31 << 8);
    // Upper rungs are on rock. Preserve drop holes and down ladders.
    if ((unsigned)(m - 0x28e) < 2 || m == 0x2b5 || (m == 0x32f && id == 346))
        return PANEL(2);
    if (m >= 0x296 && m != 0x2af && behavior(m) == 0x61)
        return tex(0x281);
    if (!solid(a))
        return tex(m);
    // Loose rocks, signs, Braille panels and the two stone pedestals.
    if ((unsigned)(m - 0x282) < 2 || m == 0x2cd || m == 0x2c0 ||
        (m >= 0x350 && behavior(m) == 8) || (m == 0x347 && id == 314))
        return tex(m) | (15 << 8);
    return PANEL(0);
}
/* Heightfield for the live map. Each tile carries a texture number, a
 * height in map pixels and the offset of its lowest front tile. */
static inline __attribute__((always_inline)) int surface_at(int x, int y) {
    int a = cell(x, y), m = a & 1023;
    int height = 0, foot = y;
    if ((FEATURES[m] & 254) == 22 && sc->secondary == 18)
        return tex(0x1c1) | (FEATURES[m] == 22 ? (m - 0x2d4 + 0x85) << 8 : 0);
    // Lower the outer fascia below eye level. Preserve the penthouses,
    // vending machines and the landing at the top of Trainer Tower.
    if (sc->inside == 2) {
        int tag = sc->secondary;
        if (tag == 177)
            return tex(m);
        int keep = tag == 192 ? m >= 0x349 && m < 0x36b :
                   tag == 159 ? ((unsigned)(x - 8) < 4 && (unsigned)(y - 13) < 7) || m < 0x319 :
                   y <= 15 && x >= 16 && x <= 24;
        if (!keep && (a & 0xc00) && !FITTINGS[m])
            return tex(m) | (18 << 8);
    }
    if (sc->gate == 6)
        return cave(y, a, m);
    // Only the blocking pot cell owns a plant. Keep the wall/floor layer
    // on the cells behind and in front of it, including in gatehouses.
    int indoor = room();
    if (indoor) {
        const u16 *p = layers(m);
        int top = p[4];
        // Keep the five shafts dark at floor level. Let the wall behind
        // them frame the opening even from one square away.
        if (sc->where == 0x3d01 && y == 26 && ((unsigned)(x - 25) < 3 || (unsigned)(x - 30) < 2))
            return tex(8);
        int face = furniture(x, y, a, p);
        if (face)
            return face;
        if ((top & ~0x12) == 0x60 || p[6] == 0x60) {
            int pot = top == 0x62 || top == 0x70;
            if (top == 0x70)
                m = cell(x, y + 1) & 1023;
            return tex(m | BACKGROUND_ONLY) | (pot ? 1 << 8 : (a & 0xc00) ? 31 << 8 : 0);
        }
    }
    if (sc->gate)
        return gate_room(m, a);

    if (indoor) {
        if (y < 7)
            return tex(0x20);
        // Primary and secondary tiles can both hold a black cutaway.
        // Only the center of a threshold gets the doorway artwork.
        if ((a & 0xc00) && !behavior(m)) {
            int flight = stairs(x, y);
            if (flight)
                return flight;
            const u16 *p = layers(m);
            if ((p[0] & ~0x400) == 0x5010 || (p[1] & ~0x400) == 0x5010)
                return p[4] == 0x5f ? PANEL(3) : PANEL(0);
        }
        if (m == 0x35)
            return television();
        // Freestanding sets have a painted edge on the floor behind them.
        if (y > 7 && (cell(x, y + 1) & 1023) == 0x35)
            return tex(cell(x - 1, y) & 1023);
        if ((cell(x, y - 1) & 1023) == 0x35) {
            // The TV front still needs the unmodified trim from 0x3d.
            if (m == 0x3d)
                return tex(9);
            int id = tex(m);
            // Preserve the console/stand on its real tile, at floor level.
            u8 *p = sc->tex[id - 1];
            fill32(p, ((const u32 *)p)[32], 128);
            return id;
        }
    }
    if (!sc->inside) {
        // The museum spans eleven columns. Its steps project beyond
        // the main wall. Leave the shrubs below the other windows intact.
        if (sc->where == 0x203 && (unsigned)(x - 19) < 11) {
            if ((unsigned)(y - 7) < 6)
                return tex(m) | (29 << 8);
            if (y == 13 && (unsigned)(x - 23) < 3)
                // The lower seven rows of the arch share the step tile.
                return tex(m) | ((64 + 44) << 8);
        }
        // The tower crosses the Route 10 / Lavender seam. Both field
        // buffers include the front steps (x=18, y=6 in town) with
        // seven tiles of padding. Keep walkable roof overhangs clear.
        if ((unsigned)(x - 22) < 7 && (sc->where == 0x0403 || sc->where == 0x1c03)) {
            unsigned up = (sc->where == 0x0403 ? 13 : 93) - y;
            if (up < 13)
                return tex(m) | (28 << 8);
            if (up < 15)
                return tex(1);
        }
        // The Five Island roof reaches the water in plan view. Expose
        // the grass under its top row and the adjacent end cap.
        // In this tileset that cap is at padded x=28 on Five Island,
        // x=76 from Water Labyrinth and x=4 from Five Isle Meadow.
        if (sc->secondary == 186 && ((m - 0x300u) < 5 || (m == 0x11f && (x >= 28 || x == 4))))
            return 0x4000 | tex(m);
        int building = facade(x, y, m, a);
        if (building)
            return building;
        // The twelve Celadon fountain tiles form one plan view. A solid
        // rim would project each slice as a separate upright wall.
        if (sc->where == 0x603 && (unsigned)(m - 0x2cd) < 12)
            return tex(m);
        int feature = FEATURES[m];
        // Profile 12 normally belongs to a sign. Here it takes the
        // plinth cutout, with a water or grass floor as appropriate.
        // The rear stones of Memorial Pillar supply two bands for
        // the front. Keep the original textures without extra walls.
        if (feature == 21)
            return tex(m);
        if (feature == 20)
            return (12 << 8) | tex(m == 0x324 ? 0x12b : 1);
        // Inset the rock face one square so the full opening remains
        // visible from the narrow approach beside the Route 10 fence.
        if (feature == 7)
            return tex(0xd9);
        if ((m == 0x7c || m == 0x35c) && FEATURES[cell(x, y + 1) & 1023] == 7)
            return 126 | (30 << 8);
        if (feature == 6)
            return gate_outside(x, y, m, a);
        // Remove only painted leaves over a live floor. Other composites
        // map to rail, foot L/R, canopy L/R, lawn or Pallet's mailbox.
        // On long runs a roof tile has no reliable foot to its south.
        // Repeat the post and both gold panels along the wall instead.
        if ((unsigned)(feature - 16) <= 3)
            return (60 << 8) + 1 + masonry[feature == 19 ? wrap(x + y, 3) : feature - 16];
        // Nugget Bridge's overhead rails include grass and a shadow.
        // Use the middle plank for the raised strip along both banks.
        if (feature == 15)
            return tex(league() ? 0x2c8 : (unsigned)(m - 0x2c5) <= 0x2a ? 0x2e5 : m) | (18 << 8);
        if (feature == 14)
            return tex(1);
        if (feature == 8)
            return tex(m | BACKGROUND_ONLY);
        if (feature == 4 && ((a & 0xc00) || m == 0x71))
            return 123 | (30 << 8);
        if (feature == 5 && (a & 0xc00))
            return 121 | (30 << 8);
        if (feature == 2)
            return (14 << 8) | tex(1);
        // Jump ledges share a top-down tile with grass or sand. Project
        // the stone band from scenery(), using Mt. Ember's own rock there.
        if (feature == 3 && (a & 0xc00))
            return (m >= 0x363 ? 121 : 125) | (18 << 8);
        int kind = feature >= 24 ? feature - 24 : behavior(m) == 2 ? 5 + ((x + y) & 1) : 0;
        if (kind)
            return (kind << 8) | (kind <= 4 ? 7 + ((grove() ? m : kind - 1) & 1) : kind <= 6 ? tex(13) : tex(1));
        if (feature == 1 && solid(a))
            return tex(m) | (15 << 8);
    }
    if (solid(a)) {
        // Remaining service counters use the same low profile.
        if (sc->inside && behavior(m) == 0x80)
            return tex(m) | (20 << 8);
        if (!sc->inside && behavior(m) == 0x84)
            return tex(m) | (19 << 8);
        // A table pushed up against a cabin bulkhead must not become
        // a third or fourth wall band when viewed across the room.
        if (y <= 8 && ship_room())
            return tex(m) | (31 << 8) | ((8 - y) << 14);
        for (int i = 0; i < 3 && solid(cell(x, foot + 1)); i++)
            foot++;
        int num = 1;
        while (num < 4 && solid(cell(x, foot - num)))
            num++;
        height = num * 16 - 1;
    }
    return tex(m) | (height << 8) | ((foot - y) << 14);
}
static int describe(int x, int y) {
    int value = surface_at(x, y);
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
    int occluderHeight, limit;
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
static __attribute__((noinline)) void column(int c) {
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
    // At Cinnabar the tallest roof crest is 60 px, other walls at most
    // 63. From eye height 11, 52 * 85 = 4420. Round up to 4608 for
    // fixed-point error and use the full draw distance everywhere else.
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
                    describe,
                    face & 1 ? 0 : 4,
                    0,
                    0,
                    FORMS,
                    SHOT->art[face],
                    s->inside == 1 ? SKY : SKY + 32 * (sx & 127),
                    layers,
                    layers,
                    0,
                    0,
                    pitch,
                    s->occluderHeight,
                    s->where == 0x803 ? 4608 << 10 : 0x7fffffff};
    ray(&p);
    SHOT->depth[c] = p.depth >> 10;
}
