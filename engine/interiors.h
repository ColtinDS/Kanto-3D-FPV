/* The common Building tileset supplies the tables and computers. Match
 * their overlay tiles, since the floor beneath them varies between rooms.
 * Center escalators and bevels are unique to the secondary bank. */
static inline __attribute__((always_inline)) void room_art(void) {
    int center = center_room();
    for (int i = 0; i < 256; i++) {
        int x = i & 15, y = i >> 4;
        int edge = x < 8 ? x : 15 - x;
        // The short return and recessed shadow sit below the glass.
        static const u8 rim[] = {0x14, 0x1e, 0x12, 0x11, 0x12, 0x13, 0x13, 0x12};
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

// A room uses at most two seat orientations. Share the Game Corner slots
// outside its layout. Safari pots get a separate slot and a full canopy.
// Convert on first use only, then cache just the floor beneath the prop.
static __attribute__((noinline, minsize)) int loose(int m, int mode, int top) {
    int slot = 9 + (top & 1);
    int height = 16, cap = m;
    u8 *cached = sc->slot + m;
    if (mode == PALM) {
        slot = 6;
        cap = 0x28e;
        height = 32;
    }
    if (!*cached) {
        prop(slot, m | FOREGROUND_ONLY, cap, height);
        *cached = 0;
    }
    return tex(m | BACKGROUND_ONLY) | (slot << 8);
}

// Map entry expands the tile rules for this room only.
static inline __attribute__((always_inline)) int fittings(int m, int top) {
    int mode = FITTINGS[m];
    if (mode >= CHAIR)
        return loose(m, mode, top);
    if (mode >= BIKE) {
        static const u8 floor[] __attribute__((section(".data.prop_floor"))) = {0x9e, 0x9e, 0x9e, 0x9f, 0, 0xee, 0x91, 0x91, 0x9f};
        return tex(0x200 + floor[mode - BIKE]) | ((mode - BIKE + 3) << 8);
    }
    switch (mode) {
    case NONE: return 0;
    case BARE:
    case POT:
        return tex(m | BACKGROUND_ONLY) | ((mode == POT) << 8);
    case WALL: return PANEL(0);
    case DOOR: return PANEL(3);
    case COUNTER: return tex(sc->gate ? 0x2a5 : 0x29e) | (18 << 8);
    case FLOOR: return tex(0x281);
    case OFFICE_FLOOR: return tex(0x334);
    // The plain metal panels are shared with the sides of the PC cabinet.
    case SHUTTER: return 131 | (60 << 8);
    case SHELF:
        return tex(m < 0x300 ? 0x29a + ((m - 0x29e) >> 3) :
                               0x30d + ((m - 0x31f) >> 3)) | (15 << 8);
    default: {
        // The top two bits encode the offset to the foot of the object.
        static const u8 profile[] __attribute__((section(".sites_a"))) = {
            [TRIM - SEAT] = 31, [HOUSING - SEAT] = 25, [TILL - SEAT] = 15,
            [DESK - SEAT] = 20, [SEAT - SEAT] = 23, [DISPLAY - SEAT] = 19,
            [CASE - SEAT] = 64 + 25, [REGISTER - SEAT] = 59
        };
        return tex(m) | (profile[mode - SEAT] << 8);
    }
    }
}

// A terminal is one cabinet. Its top and feet are painted into the
// adjacent cells in the overhead view. Assemble the two 16px bands
// without turning the walkable floor tile into a second front face.
static inline __attribute__((always_inline)) int cabinet(int x, int y) {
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
    // Shared indoor statue art. Its crown overlays the floor behind
    // the base, or the north wall in the Indigo Plateau lobby.
    if (top == 0x100)
        return (a & 0xc00) ? PANEL(0) : tex(m | BACKGROUND_ONLY);
    if (top == 0x120 || top == 0x306 || FITTINGS[m] == STATUE)
        return tex(m | BACKGROUND_ONLY) | (2 << 8);
    // The near wall covers four plinths in Lance's corridor.
    // Only these blocked cells have a crown immediately behind them.
    if (m == 0x290 && (cell(x, y - 1) & 1023) == 0x240)
        return tex(0x310) | (2 << 8);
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
    return fittings(m, top);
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
