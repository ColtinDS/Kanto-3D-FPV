/* Room boundaries share the same panel and doorway routine. Select the eight
 * retail layouts, then use the local metatiles, including both halls of
 * Cycling Road. Only synthetic texture slots change, never the live map. */
#define PANEL(n) (TILE_N + 1 + (n) + (60 << 8))
#define BAND(n) sc->tex[TILE_N + (n)]
static __attribute__((noinline)) void gate_art(void) {
    int id = WORLD->layoutId;
    // 176 is Route 12. 208/209 are the Saffron halls. 220 is the
    // shared lookout, 221 the Route 2 halls, 222 the League, 223 the
    // two-lane Route 16 hall and 224 the remaining east-west halls.
    int hall = id == 176 || (unsigned)(id - 208) < 2 || (unsigned)(id - 220) < 5;
    if (room())
        classify(FITTINGS, indoor, hall ? 64 * 3 : sc->secondary - 36);
    int tower = (unsigned)(id - 161) < 7;
    sc->gate = tower ? 2 : hall;
    if (id == 118) {
        sc->gate = 3; // S.S. Anne exterior
        return;
    }
    if (WORLD->type == 4 && !room() && sc->inside) {
        sc->gate = 6;
        static const u16 faces[] __attribute__((section(".data.cave_faces"))) = {0x299, 0x2c4, 0x297, 0x28f};
        fill32(FORMS + 60 * 16, 0x20202020, 16);
        for (int i = 0; i < 4; i++)
            copy32(BAND(i), texture(faces[i]), 256);
        copy32(BAND(4), BAND(0), 512);
        arch(BAND(4), 25, 0x8e, 0xa4);
        return;
    }
    if (id == 315)
        sc->gate = 5;
    if (id == 123)
        sc->gate = 4;
    int indoors = sc->gate || room();
    int panel = sc->gate >= 4 ? 6 : sc->gate;
    if (!panel && indoors)
        panel = (id == 34 || id == 36) ? 8 : id == 37 ? 9 :
                id == 10 ? 5 : ship_room() ? 6 : (unsigned)(id - 173) < 2 ? 7 : 3 + center_room();
    // The outdoor range includes Routes 2-23 and Viridian Forest.
    // Saffron's city layout is 207. Skip the work on unrelated maps.
    if (!indoors && ((unsigned)(id - 90) > 27 && id != 207 && id != 87 && id != 147))
        return;
    fill32(FORMS + 60 * 16, indoors ? 0x20202020 : 0x30303030, 16);
    // Stack a continuous face bottom first. Windows and metal roof
    // come straight from the loaded graphics, with a separate reveal.
    // Saffron and Cinnabar share wall indices in different tilesets.
    // Viridian has a different pair for the maze dividers.
    static const u16 faces[][3] __attribute__((section(".sites_b"))) = {
        {0x65, 0x1b5, 0x184}, {0x28f, 0x287, 0x287}, {0x2a0, 0x298, 0x298},
        {0x28, 0x20, 0x20},   {0x28c, 0x284, 0x284}, {0x28d, 0x285, 0x285},
        {0x291, 0x28c, 0x28c}, {0x28d, 0x28d, 0x28d}, {0x28b, 0x283, 0x283},
        {0x2a3, 0x29b, 0x29b}};
    // Lowering rows of rocks exposes the cutaway beside them. Reuse
    // the Power Plant's intact wall bands behind the loose props.
    static const u16 plant[] __attribute__((section(".data.plant"))) = {0x295, 0x28d, 0x285};
    const u16 *face = id == 168 ? plant : faces[panel];
    for (int i = 0; i < 3; i++) {
        const u8 *src = texture(face[i]);
        copy32(BAND(i), src, 256);
        copy32(BAND(i + 3), src, 256);
    }
    // Each pair of nibble indices runs from the jamb to the centre.
    // The same reveal shades a deep hall outside or daylight inside.
    static const u8 portal[][4] __attribute__((section(".sites_b"))) = {
        {0x02, 0x77, 0x77, 0x77}, {0x01, 0x37, 0x77, 0x77},
        {0x01, 0x23, 0x77, 0x77}, {0x01, 0x23, 0x37, 0x77},
        {0x01, 0x23, 0x38, 0x88}, {0x01, 0x23, 0x48, 0x89},
        {0x01, 0x23, 0x89, 0x99}, {0x01, 0x23, 0x99, 0x99},
        {0x01, 0x23, 0x99, 0x55}, {0x01, 0x23, 0x55, 0x55},
        {0x01, 0x23, 0x55, 0x54}, {0x01, 0x23, 0x44, 0x44},
        {0x01, 0x23, 0x44, 0x44}, {0x01, 0x23, 0x44, 0x44},
        {0x01, 0x23, 0x44, 0x44}, {0x01, 0x23, 0x44, 0x44},
        {0x01, 0x23, 0x44, 0x44}, {0x01, 0x23, 0x46, 0x64},
        {0x01, 0x23, 0x66, 0x66}, {0x01, 0x23, 0x66, 0x66},
        {0x01, 0x23, 0x33, 0x33}, {0x01, 0x23, 0x33, 0x33},
        {0x01, 0x22, 0x22, 0x22}, {0x01, 0x11, 0x11, 0x11},
        {0x00, 0x00, 0x00, 0x00},
    };
    static const u8 color[][10] __attribute__((section(".data.door"))) = {
        {0x27, 0x21, 0x25, 0x26, 0x15, 0x15, 0x15, 0x23, 0x24, 0x34},
        {0x12, 0x04, 0xc3, 0x03, 0x09, 0x05, 0x0a, 0x0d, 0x07, 0x06}
    };
    // Recessed portal and threshold, matching the wall and floor palette.
    for (int i = 0; i < 512; i++) {
        int x = i & 15, h = (i & 256 ? 31 : 15) - ((i >> 4) & 15);
        int edge = x < 8 ? x : 15 - x;
        if (h < 25) {
            int pair = portal[h][edge >> 1];
            ((u8 *)sc->tex)[(TILE_N + 3) * 256 + i] = color[indoors && panel != 6][edge & 1 ? pair & 15 : pair >> 4];
        }
        if (indoors && panel != 4) {
            int recolor = sc->gate ? 0 : 0xd0;
            // Indoor maps have no outdoor terrain table or cliff textures,
            // so slots 119-126 are free for two bands each of front,
            // lower side, upper side, and landing. Texture IDs start at 1.
            // Vertical risers on 1F. On the landing, treads recede west.
            static const u8 step[] = {0xc2, 0xce, 0xc4, 0xc1};
            ((u8 *)sc->tex)[119 * 256 + i] = step[h & 3] ^ recolor;
            static const u8 landing[] __attribute__((section(".data.landing"))) = {
                0xc1, 0xc2, 0xc2, 0xc1, 0xc1, 0xc2, 0xc3, 0xc1, 0xc1, 0xc3, 0xce, 0xc1, 0xc1, 0xce, 0xc4, 0xc2};
            ((u8 *)sc->tex)[125 * 256 + i] = landing[(i >> 8) * 8 + (x >> 1)] ^ recolor;
            // On the flanks follow the tread outline instead of wrapping
            // stripes around the corner. Keep the shadow under each lip.
            for (int k = 0; k < 2; k++) {
                int drop = 3 * (1 + (x >> 2)) + k * 12 + 3 - h;
                static const u8 trim[] __attribute__((section(".data.trim"))) = {0xc1, 0xc4, 0xce, 0xc2, 0xc3, 0xc3};
                ((u8 *)sc->tex)[(121 + k * 2) * 256 + i] =
                    (drop < 6 ? trim[drop < 0 ? 0 : drop] : h < 2 ? 0xc2 : 0xce) ^ recolor;
            }
        }
    }
    for (int i = 0; i < 32; i++) {
        int rise = (2 + (i >> 2)) * 3;
        FORMS[61 * 16 + i] = rise;
        FORMS[21 * 16 + (i ^ 15)] = rise;
    }
}

static inline __attribute__((always_inline)) int gate_outside(int x, int y, int m, int a) {
    // The walkable side mat, and the path north of a gate, are one
    // cell in front of the corresponding wall. Keep the approach clear.
    int above = cell(x, y - 1) & 1023;
    // Keep one opening across the two actual approach columns.
    if (m == 0x191 || above == 0x179 || above == 0x2dc) {
        if (x == 21) // Route 12 has a single doorway here.
            return PANEL(3);
        // The western Route 2 gate and Safari are offset by one tile.
        int reverse = (x >> 1) == 6 || above == 0x2dc;
        return PANEL(3) | 0x8000 | (((x & 1) == reverse) << 14);
    }
    if (!(a & 0xc00))
        return tex(1);
    if ((cell(x - 1, y) & 1023) == 0x140 || (cell(x + 1, y) & 1023) == 0x144 ||
        above == 0x311 || above == 0x2e6 ||
        above == 0x295 || above == 0x29c)
        return PANEL(3);
    return PANEL(0);
}

static __attribute__((noinline)) int gate_room(int m, int a) {
    // Keep the gangway horizontal, with a short rail on either side.
    if (sc->gate == 3)
        return tex(m) | ((m == 0x302 || m == 0x303) ? 18 << 8 : 0);
    // The open deck and harbors carry indoor map types. Keep the sea
    // horizontal right through the border, behind the rail and ferry.
    if (sc->gate == 4) {
        if (m == 0x385 || m == 0x380)
            return PANEL(3);
        if (m == 0x396 || m == 0x377)
            return tex(m) | (15 << 8);
        if (!(a & 0xc00))
            return tex(m);
        if (m >= 0x37e)
            return PANEL(0);
        return m < 0x350 || m >= 0x379 ?
            tex(0x12b) : tex(0x35c) | (18 << 8);
    }
    if (sc->gate == 5) {
        if (m == 0x2c9)
            return PANEL(3);
        if (m < 0x280 || m == 0x287 || m == 0x2a5 || (unsigned)(m - 0x2ac) < 4)
            return tex(0x12b);
        if ((unsigned)(m - 0x28c) < 4 || (unsigned)(m - 0x294) < 4 || m == 0x29d)
            return tex(0x28d) | (18 << 8);
        return tex(m) | ((a & 0xc00) ? (31 << 8) : 0);
    }
    if (sc->gate == 2) {
        if (!(a & 0xc00))
            return tex(m);
        // Each flight covers three rows. List the two columns of each
        // row in approach order. Lower floors alternate east and west.
        static const u8 steps[] __attribute__((section(".data.tower_steps"))) = {
            0x9d, 0x9f, 0x96, 0xa4, 0x9e, 0xac, 0xbc, 0xbb, 0xc4, 0xc3, 0xcc, 0xd5,
            0xb1, 0xb2, 0xb9, 0xba, 0xc1, 0xc2, 0xbe, 0xa6, 0xad, 0xae, 0xb5, 0xb6, 0xa5};
        for (u32 i = 0; i < sizeof steps; i++)
            if (m == 0x200 + steps[i])
                return i < 12 ? 120 | ((61 + (i & 1)) << 8) : 126 + (i & 1);
        // Leave headstones separate from the uninterrupted perimeter.
        if ((m <= 0x2a0 && (m | 2) != 0x293) || m == 0x2ce)
            return PANEL(0);
        return tex(m) | (15 << 8);
    }
    if (!m)
        return PANEL(0);
    // 3 rows of 6 stair tiles at stride 8. The left pair is the
    // upper landing, the middle pair is walkable, the right pair rises.
    int local = m - 0x2aa;
    if ((unsigned)local < 22 && (local & 7) < 6) {
        int col = local & 7;
        if (col < 2)
            return local < 8 || local >= 16 ? tex(0x2a5) | (18 << 8) : 126 + col;
        if (col < 4)
            return tex(0x281);
        return 120 | ((61 + (col & 1)) << 8);
    }
    return tex(m) | ((a & 0xc00) ? (15 << 8) : 0);
}
