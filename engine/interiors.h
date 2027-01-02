/* The shared Building tileset supplies desk surfaces and computers.
 * The room rules cover each tabletop, including alternate floors.
 * Center escalators and bevels are unique to the secondary bank. */
static inline __attribute__((always_inline)) void room_art(void) {
    int center = center_room();
    for (int i = 0; i < 256; i++) {
        int x = i & 15, y = i >> 4;
        int edge = x ^ ((x >> 3) * 15);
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
        static const u8 rails[] = {0x91, 0x9e, 0x9a, 0x9a, 0x9a, 0x9a, 0x9a, 0x9a};
        int rail = rails[edge];
        int tread = 0x92 - (y & 1);
        int drop = (x >> 1) * 3;
        for (int k = 0; k < 2; k++) {
            sc->tex[119 + k][i] = edge < 3 ? rail : tread;
            int d = y + 16 - k * 16 - drop;
            sc->tex[121 + k][i] = d <= 3 ? 0x9e : d < 7 ? 0x9a : 0x9b;
        }
        int trim = y ^ ((y >> 3) * 15);
        static const u8 levels[] = {0x91, 0x93, 0x92, 0x92};
        int step = levels[x & 3];
        int lip = rails[trim];
        sc->tex[126][i] = trim < 3 ? lip : step;
        sc->tex[127][i] = trim < 3 ? lip : x < 5 || trim * 4 + x < 22 ? 0x91 : step;
    }
}

// Keep the indoor mode IDs and the cache offset in sync with loose.inc.
typedef char loose_offsets[CHAIR == 28 && PALM == 29 && FALLEN == 31 && REAR == 32 &&
                           __builtin_offsetof(struct Camera3, slot) == 424 ? 1 : -1];
static __attribute__((naked, noinline)) int loose(int m, int mode, int top) {
    __asm__ volatile(".include \"engine/loose.inc\"");
}

// Map entry expands the tile rules for this room only.
static inline __attribute__((always_inline)) int fittings(int m, int top) {
    int mode = FITTINGS[m];
    if (mode >= CHAIR)
        return loose(m, mode, top);
    if (mode == DRAWER)
        return tex(0x109);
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
            [CUSHION - DISPLAY] = 45, [TRIM - DISPLAY] = 31,
            [HOUSING - DISPLAY] = 25, [TILL - DISPLAY] = 15,
            [DESK - DISPLAY] = 20, [SEAT - DISPLAY] = 23, [DISPLAY - DISPLAY] = 19,
            [CASE - DISPLAY] = 64 + 25, [REGISTER - DISPLAY] = 59
        };
        return tex(m) | (profile[mode - DISPLAY] << 8);
    }
    }
}

// Reassemble the two upright bands of a terminal or the burgled
// house drawer. The base occupies eight or ten rows of the walkable
// tile. That tile still gets an unobstructed floor in the field.
static inline __attribute__((always_inline)) int cabinet(int x, int y, int m) {
    int n = m == 0x62 ? 128 : 160;
    const u8 *lower = texture(cell(x, y + 1) & 1023);
    u8 (*dest)[256] = sc->tex + 128;
    for (int k = 2; k; --k) {
        const u8 *upper = texture(cell(x, y--) & 1023);
        fast_copy(*dest, upper + n, 256 - n);
        fast_copy(*dest + 256 - n, lower, n);
        lower = upper;
        ++dest;
    }
    return 129 | (24 << 8);
}

static __attribute__((section(".tables.code"), noinline)) int furniture(int x, int y, int a, const u16 *p) {
    int top = p[4], m = a & 1023;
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
    // 0x28d is the top left of the damaged drawer in Cerulean.
    if (top == 0x114d || top == 0x28d)
        return cabinet(x, y, m);
    if (top == 0x116d) {
        const u8 *floor = texture(m) + 128;
        copy32(sc->tex[132], floor, 128);
        copy32(sc->tex[132] + 128, floor, 128);
        return 133;
    }
    if ((top & ~2) == 0x59)
        return tex(m) | (26 << 8);
    if ((top & ~2) == 0x79)
        return tex(m | BACKGROUND_ONLY);
    if (center_room()) {
        // Route every panel of Celio's unit to one common front row.
        if (WORLD->layoutId == 271 && (unsigned)(x - 19) < 6 && (unsigned)(y - 8) < 5)
            return tex(m) | (27 << 8);
        if ((unsigned)(m - 0x2d8) < 2)
            return (m & 1) ? 127 : 120 | (61 << 8);
        if ((unsigned)(m - 0x2e3) < 2)
            return (m & 1) ? 128 : 127;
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
        int kind = behavior(m) - 0x6c;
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
