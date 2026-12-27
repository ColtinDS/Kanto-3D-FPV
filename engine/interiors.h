/* The common Building tileset supplies the tables and computers. Match
 * their overlay tiles, since the floor beneath them varies between rooms.
 * Center escalators and bevels are unique to the secondary bank. */
static __attribute__((noinline)) int center_room(void) {
    return (u32)sc->layout->tilesets[1] == ROM_gTileset_Building + 48;
}
static __attribute__((noinline)) void room_art(void) {
    int center = center_room();
    for (int i = 0; i < 256; i++) {
        int x = i & 15, y = i >> 4;
        int edge = x < 8 ? x : 15 - x;
        // The short return and recessed shadow sit below the glass.
        static const u8 rim[] __attribute__((section(".sites_a"))) = {0x14, 0x1e, 0x12, 0x11, 0x12, 0x13, 0x13, 0x12};
        sc->tex[134][i] = y > 11 && edge < 2 ? 0x11 + edge * 2 : rim[y & 7];
        // Plain side panels with a vent, never a duplicate display.
        int shade = edge == 0 || y == 15 ? 0x11 : edge == 1 ? 0x13 : 0x12;
        sc->tex[130][i] = y < 7 && (y & 1) && edge > 3 ? 0x11 : shade;
        sc->tex[131][i] = y == 8 ? 0x14 : shade;
        if (!center)
            continue;
        // Westbound escalator. Two bands of treads, a sloping flank,
        // and two horizontal approach textures. Palette 9 is the rail.
        int rail = edge == 0 ? 0x91 : edge == 1 ? 0x9e : 0x9a;
        int tread = y & 1 ? 0x91 : 0x92;
        int drop = (x >> 1) * 3;
        for (int k = 0; k < 2; k++) {
            sc->tex[119 + k][i] = edge < 3 ? rail : tread;
            int d = y + 16 - k * 16 - drop;
            sc->tex[121 + k][i] = d <= 3 ? 0x9e : d < 7 ? 0x9a : 0x9b;
        }
        int trim = y < 8 ? y : 15 - y;
        static const u8 levels[] = {0x91, 0x93, 0x92, 0x92};
        int step = levels[x & 3];
        int lip = trim == 0 ? 0x91 : trim == 1 ? 0x9e : 0x9a;
        sc->tex[126][i] = trim < 3 ? lip : step;
        sc->tex[127][i] = trim < 3 ? lip : x < 5 || trim * 4 + x < 22 ? 0x91 : step;
    }
}

// Key secondary art by tileset as well as metatile. An ID in one
// house can be stairs, a wall or a warp in the next. These runs only
// affect the camera. Banks are in retail Building descriptor order.
// Each bank header stores the descriptor offset in eight-byte units
// and the number of runs to skip. Each run packs a 10-bit metatile,
// a two-bit length minus one and a four-bit surface type.
#define SET(bank, ...) ((bank) * 3 + (sizeof((u16[]){__VA_ARGS__}) << 7)), __VA_ARGS__
#define RUN(lo, hi, mode) ((lo) | (((hi) - (lo)) << 10) | ((mode) << 12))
enum { BARE, WALL, DESK, SHELF, TILL, DOOR, FLOOR, POT, SEAT, TRIM, CASE, HOUSING, DISPLAY };
static __attribute__((noinline)) int fittings(int m) {
    static const u16 rules[] = {
        // Shared seats, stair trim and potted plants
        SET(0,
            RUN(0x175, 0x175, DOOR),
            RUN(0x04b, 0x04b, SEAT), RUN(0x04e, 0x04e, SEAT), RUN(0x0c0, 0x0c0, TRIM),
            RUN(0x0c6, 0x0c7, SEAT), RUN(0x102, 0x102, BARE), RUN(0x103, 0x103, POT),
            RUN(0x126, 0x127, SEAT), RUN(0x12e, 0x12e, BARE), RUN(0x136, 0x136, POT),
            RUN(0x167, 0x167, SEAT), RUN(0x16f, 0x16f, SEAT), RUN(0x173, 0x173, SEAT)),
        // Mart
        SET(1,
            RUN(0x285, 0x285, WALL), RUN(0x295, 0x295, WALL),
            RUN(0x296, 0x297, BARE), RUN(0x298, 0x299, WALL), RUN(0x29d, 0x29d, TILL),
            RUN(0x29e, 0x29f, SHELF), RUN(0x2a0, 0x2a1, BARE), RUN(0x2a5, 0x2a5, DESK),
            RUN(0x2a6, 0x2a7, SHELF), RUN(0x2a8, 0x2aa, BARE), RUN(0x2ad, 0x2ad, DESK),
            RUN(0x2ae, 0x2af, SHELF), RUN(0x2b0, 0x2b2, DESK), RUN(0x2b7, 0x2b7, BARE),
            RUN(0x2bc, 0x2be, BARE), RUN(0x2c1, 0x2c2, DESK)),
        // Center and Indigo Plateau
        SET(2,
            RUN(0x2a1, 0x2a2, FLOOR),
            RUN(0x2a8, 0x2a8, WALL), RUN(0x2ae, 0x2ae, WALL), RUN(0x2b0, 0x2b0, FLOOR),
            RUN(0x2b6, 0x2b6, FLOOR), RUN(0x2d3, 0x2d3, WALL), RUN(0x2d7, 0x2d7, WALL),
            RUN(0x2da, 0x2da, FLOOR), RUN(0x2df, 0x2df, WALL), RUN(0x320, 0x320, FLOOR),
            RUN(0x326, 0x326, FLOOR), RUN(0x33e, 0x33f, WALL)),
        // Warden's house
        SET(5,
            RUN(0x2a4, 0x2a4, DESK), RUN(0x2ef, 0x2f1, DESK)),
        // Bedroom
        SET(8,
            RUN(0x28c, 0x28c, DESK), RUN(0x294, 0x294, DESK)),
        // Laboratories
        SET(9,
            RUN(0x2a8, 0x2aa, DESK), RUN(0x2ab, 0x2ac, CASE), RUN(0x2b3, 0x2b4, HOUSING), RUN(0x2e0, 0x2e2, DESK),
            RUN(0x2e8, 0x2ea, DESK), RUN(0x2f0, 0x2f2, DESK), RUN(0x30d, 0x30f, DESK),
            RUN(0x311, 0x312, DESK)),
        // Gym mats end at the doorway. The pink puzzle walls share
        // Fuchsia's floor art. Their collision stays with the game.
        SET(10, RUN(0x282, 0x282, FLOOR), RUN(0x28a, 0x28a, BARE), RUN(0x29b, 0x29b, DOOR)),
        // Viridian Gym. Keep the statue and the spinner lanes uncovered.
        SET(11,
            RUN(0x298, 0x298, WALL), RUN(0x29a, 0x29d, WALL), RUN(0x29f, 0x2a0, WALL),
            RUN(0x2a2, 0x2a5, WALL), RUN(0x2a6, 0x2a8, WALL),
            RUN(0x2ad, 0x2ae, WALL), RUN(0x2b0, 0x2b1, WALL),
            RUN(0x2b3, 0x2b3, DOOR), RUN(0x2b8, 0x2b9, WALL),
            RUN(0x2cc, 0x2cc, WALL), RUN(0x2d1, 0x2d1, WALL)),
        SET(16, RUN(0x2b8, 0x2b8, POT)),
        // Saffron Gym. Dividers and end caps are plan views of a wall.
        // Keep the north-facing columns, warp pads and door separate.
        SET(18,
            RUN(0x284, 0x284, WALL), RUN(0x28c, 0x28c, WALL), RUN(0x28e, 0x28e, DOOR),
            RUN(0x294, 0x295, WALL), RUN(0x29d, 0x29d, WALL)),
        // Cinnabar Gym. Only the ends and sides of the green partitions.
        SET(19,
            RUN(0x284, 0x287, WALL), RUN(0x28c, 0x28f, WALL),
            RUN(0x294, 0x294, WALL), RUN(0x296, 0x296, WALL),
            RUN(0x29c, 0x29c, WALL), RUN(0x2a4, 0x2a4, WALL),
            RUN(0x2b0, 0x2b0, WALL), RUN(0x2bd, 0x2be, WALL),
            RUN(0x2d6, 0x2d7, WALL), RUN(0x2dc, 0x2df, WALL)),
        // Tanoby Chambers have a black lower half on the exit row.
        SET(48,
            RUN(0x298, 0x298, WALL), RUN(0x2b4, 0x2b5, WALL),
            RUN(0x2b6, 0x2b6, DOOR), RUN(0x2b7, 0x2b7, WALL)),
        // Display cases
        SET(13,
            RUN(0x2bc, 0x2be, DESK)),
        // S.S. Anne
        SET(20,
            RUN(0x356, 0x356, WALL), RUN(0x35e, 0x35e, DOOR), RUN(0x366, 0x366, WALL),
            RUN(0x286, 0x288, WALL), RUN(0x28e, 0x28f, WALL), RUN(0x2b6, 0x2b6, WALL),
            RUN(0x2be, 0x2be, WALL), RUN(0x2ca, 0x2ca, WALL), RUN(0x2cb, 0x2cb, DOOR),
            RUN(0x2cc, 0x2cc, WALL), RUN(0x2d0, 0x2d3, DESK), RUN(0x2d4, 0x2d4, DESK),
            RUN(0x2d8, 0x2db, DESK), RUN(0x305, 0x307, DESK), RUN(0x30d, 0x30f, DESK),
            RUN(0x342, 0x344, DESK), RUN(0x34a, 0x34c, DESK)),
        // Department store, including the roof
        SET(29,
            RUN(0x2f8, 0x2fa, BARE), RUN(0x300, 0x302, DESK), RUN(0x303, 0x303, BARE),
            RUN(0x308, 0x30a, BARE), RUN(0x310, 0x311, BARE), RUN(0x318, 0x319, BARE),
            RUN(0x31c, 0x31c, TILL), RUN(0x31f, 0x321, SHELF), RUN(0x324, 0x324, DESK),
            RUN(0x327, 0x329, SHELF), RUN(0x330, 0x331, SHELF), RUN(0x334, 0x335, SEAT),
            RUN(0x34b, 0x34c, DESK), RUN(0x353, 0x354, DESK)),
        // Seats
        SET(30,
            RUN(0x2e6, 0x2e7, SEAT)),
        // Sea Cottage
        SET(32,
            RUN(0x099, 0x099, TILL), RUN(0x29c, 0x29c, TILL), RUN(0x2a4, 0x2a4, TILL),
            RUN(0x2a5, 0x2a6, DISPLAY), RUN(0x2af, 0x2b0, TILL),
            RUN(0x2b3, 0x2b3, TILL)),
        // Offices
        SET(33,
            RUN(0x2b8, 0x2bb, DESK), RUN(0x2c3, 0x2c4, DESK), RUN(0x300, 0x301, BARE),
            RUN(0x302, 0x302, WALL), RUN(0x308, 0x309, POT), RUN(0x313, 0x316, DESK),
            RUN(0x317, 0x317, DESK), RUN(0x31b, 0x31e, DESK), RUN(0x31f, 0x31f, DESK),
            RUN(0x323, 0x326, DESK), RUN(0x327, 0x327, DESK), RUN(0x32e, 0x32f, DESK),
            RUN(0x34d, 0x34e, BARE), RUN(0x34f, 0x34f, WALL), RUN(0x355, 0x356, POT),
            RUN(0x36d, 0x36f, DESK), RUN(0x388, 0x389, DESK), RUN(0x391, 0x391, DESK),
            RUN(0x396, 0x396, BARE), RUN(0x397, 0x398, DESK), RUN(0x3a8, 0x3a8, DESK),
            RUN(0x3ad, 0x3af, DESK), RUN(0x3b5, 0x3b7, DESK), RUN(0x3bd, 0x3bf, DESK)),
        // Underground paths
        SET(34,
            RUN(0x297, 0x297, WALL), RUN(0x29b, 0x29b, WALL), RUN(0x29f, 0x29f, WALL),
            RUN(0x2a3, 0x2a6, WALL), RUN(0x2a7, 0x2a7, WALL)),
        // Safari Zone and island homes
        SET(36,
            RUN(0x29f, 0x29f, TILL), RUN(0x2a6, 0x2a7, TILL), RUN(0x2af, 0x2af, TILL),
            RUN(0x2ba, 0x2bb, TILL), RUN(0x2c2, 0x2c2, SEAT), RUN(0x2c4, 0x2c5, DISPLAY),
            RUN(0x2df, 0x2df, SEAT), RUN(0x2e3, 0x2e3, SEAT), RUN(0x2e9, 0x2e9, DESK),
            RUN(0x2f1, 0x2f1, DESK)),
        // Mansion
        SET(37,
            RUN(0x2e3, 0x2e4, WALL), RUN(0x2f0, 0x2f1, SEAT), RUN(0x310, 0x312, DESK),
            RUN(0x318, 0x31a, DESK), RUN(0x35a, 0x35b, SEAT), RUN(0x375, 0x377, DESK)),
        // Cafe
        SET(38,
            RUN(0x292, 0x293, DESK), RUN(0x29a, 0x29b, DESK), RUN(0x2b9, 0x2bb, DESK),
            RUN(0x2c1, 0x2c3, DESK), RUN(0x2cd, 0x2ce, SEAT), RUN(0x2e6, 0x2e6, SEAT)),
        // School
        SET(39,
            RUN(0x299, 0x29a, DESK)),
        // Clubs, Day Care and matching houses
        SET(40,
            RUN(0x29d, 0x29f, DESK), RUN(0x2a5, 0x2a7, DESK), RUN(0x2b7, 0x2b7, DESK),
            RUN(0x2c0, 0x2c1, SEAT), RUN(0x2c8, 0x2cb, SEAT), RUN(0x2e9, 0x2e9, DESK),
            RUN(0x2f9, 0x2f9, DESK), RUN(0x2fc, 0x2fc, DESK), RUN(0x2ff, 0x2ff, DESK),
            RUN(0x302, 0x302, WALL), RUN(0x304, 0x304, DESK), RUN(0x307, 0x307, SEAT), RUN(0x309, 0x309, SEAT),
            RUN(0x30e, 0x310, POT), RUN(0x319, 0x31a, DESK)),
        // Condominiums
        SET(41,
            RUN(0x289, 0x289, WALL), RUN(0x29d, 0x29f, DESK), RUN(0x2a0, 0x2a1, FLOOR),
            RUN(0x2c8, 0x2c9, BARE),
            RUN(0x2ca, 0x2ca, WALL), RUN(0x2cd, 0x2cf, DESK), RUN(0x2d0, 0x2d1, POT),
            RUN(0x2d5, 0x2d7, DESK), RUN(0x2dd, 0x2df, DESK), RUN(0x2e5, 0x2e7, DESK)),
        // Burgled house
        SET(42,
            RUN(0x28d, 0x28e, TRIM), RUN(0x295, 0x296, TILL), RUN(0x29a, 0x29a, SEAT),
            RUN(0x29e, 0x29e, BARE), RUN(0x2b0, 0x2b0, DESK)),

    };
    // The common equipment tile 0x99 is part of the stacked side
    // console only in the Sea Cottage. Let that bank decide its height.
    unsigned bank = m < 640 && m != 0x99 ? 0 : ((u32)sc->layout->tilesets[1] - ROM_gTileset_Building) >> 3;
    const u16 *end = rules + sizeof rules / sizeof rules[0];
    for (const u16 *p = rules; p < end;) {
        unsigned head = *p++, count = head >> 8;
        if ((head & 255) != bank) {
            p += count;
            continue;
        }
        while (count--) {
            unsigned r = *p++;
            if ((unsigned)m - (r & 1023) > ((r >> 10) & 3))
                continue;
            switch (r >> 12) {
            case BARE: return tex(m | BACKGROUND_ONLY);
            case WALL: return PANEL(0);
            case DOOR: return PANEL(3);
            case FLOOR: return tex(0x281);
            case POT: return tex(m | BACKGROUND_ONLY) | (1 << 8);
            case SHELF:
                return tex(bank == 3 ? 0x29a + ((m - 0x29e) >> 3) :
                                       0x30d + ((m - 0x31f) >> 3)) | (15 << 8);
            default: {
                // The top two bits encode the offset to the foot of the object.
                static const u8 profile[] = {
                    [DESK] = 20, [TILL] = 15, [SEAT] = 23, [TRIM] = 31,
                    [CASE] = 64 + 25, [HOUSING] = 25, [DISPLAY] = 19
                };
                return tex(m) | (profile[r >> 12] << 8);
            }
            }
        }
        break;
    }
    return 0;
}
#undef SET
#undef RUN

// A terminal is one cabinet. Its top and feet are painted into the
// adjacent cells in the overhead view. Assemble the two 16px bands
// without turning the walkable floor tile into a second front face.
static __attribute__((section(".tables.code"), noinline)) int cabinet(int x, int y) {
    const u8 *front = texture(0x62);
    const u8 *base = texture(cell(x, y + 1) & 1023);
    copy32(sc->tex[128], front + 128, 128);
    copy32(sc->tex[128] + 128, base, 128);
    copy32(sc->tex[129] + 128, front, 128);
    copy32(sc->tex[129], texture(cell(x, y - 1) & 1023) + 128, 128);
    return 129 | (24 << 8);
}

static __attribute__((section(".tables.code"), noinline)) int furniture(int x, int y, int a, const u16 *p) {
    int top = p[4], bottom = p[6], m = a & 1023;
    if ((top & ~0x22) == 0x1149 || (top & ~2) == 9 || (top & ~6) == 0x408 ||
        (m < 640 && (top & ~0x461) == 0x214))
        return tex(m) | (20 << 8);
    if (top == 0x114d)
        return cabinet(x, y);
    if (top == 0x116d) {
        const u8 *floor = texture(m) + 128;
        copy32(sc->tex[132], floor, 128);
        copy32(sc->tex[132] + 128, floor, 128);
        return 133;
    }
    if (top == 0x97)
        return tex(m) | (25 << 8);
    // The upper trim is a source for the front face. A stand-alone
    // terminal has no second cabinet on the floor behind it.
    if (bottom == 0x113d && top != 0x833c)
        return tex(m) | (15 << 8);
    if ((top & ~2) == 0x59)
        return tex(m) | (26 << 8);
    if ((top & ~2) == 0x79)
        return tex(m | BACKGROUND_ONLY);
    if (center_room()) {
        // Route every panel of Celio's unit to one common front row.
        if (WORLD->layoutId == 271 && (unsigned)(x - 19) < 6 && (unsigned)(y - 8) < 5)
            return tex(m) | (27 << 8);
        int offset = m - 0x2d0;
        if ((unsigned)offset < 18 && (offset & 7) < 2)
            return offset == 8 ? 120 | (61 << 8) : offset == 9 ? 127 : tex(0x281);
        offset -= 11;
        if ((unsigned)offset < 18 && (offset & 7) < 2)
            return offset == 8 ? 128 : offset == 9 ? 127 : tex(0x281);
    }
    return fittings(m);
}

// The rest of the common indoor stairs occupy two columns beside a
// warp. Its behavior gives both direction and rise. Only the solid
// footprint is replaced. The retail approach and warp are untouched.
static inline __attribute__((always_inline)) int stairs(int x, int y) {
    const struct Events *ev = WORLD->events;
    for (int i = 0; ev && i < ev->doors; i++) {
        const struct Door *w = ev->door + i;
        int u = w->x + 7, v = w->y + 7;
        if ((unsigned)(y - v + 2) > 3)
            continue;
        int m = cell(u, v) & 1023;
        int kind = (u8)bank(m)->attributes[index_of(m)] - 0x6c;
        int col = ((kind & 1) ? u - x : x - u) - 1;
        if ((unsigned)kind < 4 && (unsigned)col < 3) {
            if (y < v || col == 2)
                return PANEL(0);
            return kind >= 2 ? 126 + (col ^ (kind & 1))
                             : 120 | (((kind ? 21 : 61) + col) << 8);
        }
    }
    return 0;
}
