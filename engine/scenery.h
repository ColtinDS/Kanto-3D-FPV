/* Scenery is generated from the active tiles and palette. A column is
 * stored bottom first, with its occupied height in byte 63. Transparent
 * texels reveal the actual ground, sky or another object behind them. */
#define ART(n) ((u8 *)sc->tex + (135 + (n) * 4) * 256)
#define SKY ((u8 *)sc->tex + 183 * 256)
// Inside, retain just the prop palette. Outside, remove the grass shades.
static __attribute__((noinline)) void prop(int id, int bottom, int top, int height) {
    const u8 *a = texture(bottom), *b = texture(top);
    // Post edges share palette 12 with the floor. Drop only the three
    // floor shades so the white highlight stays intact.
    static const u8 palettes[] __attribute__((section(".data.palettes"))) = {0, 0, 0, 8, 8, 8, 8, 0, 12, 8, 8, 7};
    int palette = bottom == 0x2b8 ? 12 : palettes[id];
    for (int x = 0; x < 16; x++) {
        u8 *col = ART(id) + 64 * x;
        // Fit a 21px bicycle onto one square, including the five
        // pixels of wheel and handlebar painted on the next floor tile.
        int u = (id == 3 || id == 4) ? ((21 * x + 8) >> 4) - 5 : x;
        const u8 *front = u < 0 ? b : a;
        for (int h = 0; h < height; h++) {
            int c = (h < 16 ? front : b)[((15 - h) & 15) * 16 + (u & 15)];
            if (sc->inside ? (c >> 4) != palette || (id == 8 && (unsigned)(c - 0xc9) < 3)
                           : (unsigned)(c - 8) < 8)
                c = 0;
            col[h] = c;
        }
        col[63] = height;
    }
}
// A room has no sky. Extend the ceiling above the wall rather than
// projecting the pitch-black off-map tile all the way to the horizon.
static __attribute__((noinline)) int ship_room(void) {
    return (u32)sc->layout->tilesets[1] == ROM_gTileset_Building + 20 * 24 &&
           WORLD->layoutId != 123; // Open deck
}
static __attribute__((noinline)) int room(void) {
    return sc->inside && ((u32)sc->layout->tilesets[0] == ROM_gTileset_Building || ship_room());
}
static inline __attribute__((always_inline)) void room_art(void);
static __attribute__((noinline)) void panorama(void) {
    // Use the normal depth cutoff everywhere except rooms where solid,
    // low props would otherwise show items or trainers through their faces.
    sc->occluderHeight = 30;
    if (sc->inside) {
        // Exact RGB555 ramps for the two ceiling blends. Keep index 0 free.
        static const u16 ceiling[][11] __attribute__((section(".data.ceiling"))) = {
            {0x5ef7, 0x6318, 0x6318, 0x6739, 0x6739, 0x6b5a, 0x6b5a, 0x6f7b, 0x6f7b, 0x739c, 0x739c},
            {0x1062, 0x1483, 0x1483, 0x18a4, 0x18a4, 0x18c4, 0x1cc5, 0x1ce5, 0x1ce5, 0x2106, 0x2106}};
        for (int i = 1; i < 12; i++)
            SHOT->sky[i] = ceiling[WORLD->type == 4][i - 1];
        for (int y = 0; y < 32; y++)
            SKY[y] = (1 + (y >> 2)) * 16;
        if (room()) {
            // The League gate has a plain pedestal, Pokemon Tower a fluted
            // column. Other indoor statues share the common base.
            int bin = WORLD->layoutId == 25;
            int base = WORLD->layoutId == 222 ? 0x32f : WORLD->layoutId == 167 ? 0x2d7 : 0x248;
            prop(0, bin ? 0x2b8 : 0x4f, bin ? 0x2b8 : 0x47, bin ? 16 : 32);
            prop(1, base, 0x240, 32);
            // ART(2) holds the tile rules. Additional indoor props use
            // free outdoor slots, indexed in the same order as fittings.
            // Each row is one source object. Preserve slot 7 for the
            // grass proximity check in rays.s. Rocks share the floor
            // palette, so read their overlay in isolation.
            static const struct {
                u8 slot, height;
                u16 base, cap;
            } props[] __attribute__((section(".data.props"))) = {
                {3, 16, 0x282, 0x281}, {4, 16, 0x284, 0x283}, {5, 16, 0x28b, 0x28b},
                {6, 22, 0x2d9, 0x2d0}, {11, 16, 0x2b6 | FOREGROUND_ONLY, 0x2b6 | FOREGROUND_ONLY},
                {8, 19, 0x380, 0x38a},
                {9, 30, 0x2c0, 0x2a8}, {10, 30, 0x2c1, 0x2a9}
            };
            int id = WORLD->layoutId;
            int k = 0, stop = 0;
            if (id == 26) { // Bike Shop
                stop = 3;
            } else if (id == 27) { // Game Corner
                k = 6;
                stop = 8;
            } else if (id == 168) { // Power Plant
                k = 3;
                stop = 5;
            } else if ((unsigned)(id - 298) < 8) { // Trainer Tower
                k = 5;
                stop = 6;
            }
            if (k == 3 || k == 5)
                sc->occluderHeight = 16;
            for (; k < stop; k++)
                prop(props[k].slot, props[k].base, props[k].cap, props[k].height);
            // Release temporary samples before pinning the wall bands.
            while (sc->next)
                sc->slot[sc->id[--sc->next]] = 0;
            for (int face = 0; face < 4; face++) {
                SHOT->art[face][1] = ART(0);
                SHOT->art[face][2] = ART(1);
                for (int i = 3; i <= 11; i++)
                    SHOT->art[face][i] = ART(i);
            }
            // Reserve one continuous wall, including the ceiling trim. Never
            // fetch the tile above the void to draw the top half of a corner.
            room_art();
        }
        return;
    }
    static const u16 sky[] __attribute__((section(".sites_b"))) = {0,      0x7ea9, 0x7ecc, 0x7eee, 0x7f10, 0x7f33,
                              0x7f78, 0x7fff, 0x7b9a, 0x6710, 0x5b2e, 0x46a7};
    for (int i = 1; i <= 11; i++)
        SHOT->sky[i] = sky[i];
    // Layered silhouettes and two banks of clouds. The panorama moves
    // with yaw and stays anchored while the player walks.
    for (int x = 0; x < 128; x++) {
        int far = 22 + (sin14(x * 1536) >> 13) + (sin14(x * 4608) >> 14);
        int mid = 27 + (sin14(x * 2560) >> 13) + (sin14(x * 5120) >> 14);
        int near = 30 + (sin14(x * 8192) >> 14);
        for (int y = 0; y < 32; y++) {
            int k = ((x + 10) & 31) - 16;
            int v = y - ((x & 32) ? 11 : 5);
            int c = y >= near ? 11 : y >= mid ? 10 : y >= far ? 9 : 1 + ((y + ((x ^ y) & 1)) >> 2);
            if (c > 6 && y < far)
                c = 6;
            // Inclusive spans of the original cloud at offsets -3 through +1.
            static const s8 lo[] = {0,-2,-3,-5,-6}, hi[] = {4,5,5,5,4};
            if ((unsigned)(v + 3) < 5 && k >= lo[v + 3] && k <= hi[v + 3])
                c = v < 1 ? 7 : 8;
            SKY[x * 32 + y] = c * 16;
        }
    }
}
static __attribute__((noinline)) void canopy(void) {
    static const u8 pieces[] __attribute__((section(".data.pieces"))) = {0x26, 0x27, 0x1e, 0x1f, 0xe, 0xf};
    for (int i = 0; i < 6; i++)
        tex(pieces[i]);
    // Two aligned halves for a tree. Eliminate overhead lawn in the
    // silhouette and restore a centered trunk and a separate ground shadow.
    for (int x = 0; x < 32; x++) {
        int side = x >> 4, u = x & 15, off = abs_i(2 * x - 31);
        u8 *col = ART(side) + u * 64;
        for (int h = 0; h < 44; h++) {
            int k = h + 4;
            int c = sc->tex[(k >> 4) * 2 + side][16 * (15 - (k & 15)) + u];
            if (c > 6 || h < 5 + ((off * off) >> 7))
                c = 0;
            if (h < 8 && off < 8)
                c = 6;
            col[h] = c;
        }
    }
}
static void tuft(void) {
    // Short light-catching tips over darker, denser blades. No random
    // number calls into the game and no changes to encounter behavior.
    u32 n = 13579;
    for (int b = 0; b < 40; b++) {
        n = n * 1664525 + 1013904223;
        int x0 = (b * 13) & 31, tall = 8 - ((n >> 16) & 1) - (b > 20 ? 2 : 0),
            lean = (int)(n >> 29) - 3;
        for (int y = 0; y < tall; y++) {
            int u = (x0 + ((lean * y * y) >> 6)) & 31;
            int shade = y * 3 < tall ? 4 : y * 4 < tall * 3 ? 3 : ((n & 1) ? 2 : 1);
            ART(2)[u * 64 + y] = shade;
            if (y + 3 < tall)
                ART(2)[((u + 1) & 31) * 64 + y] = shade == 4 ? 4 : shade + 1;
        }
    }
}
static __attribute__((noinline)) int grove(void) {
    u32 t = (u32)sc->layout->tilesets[1];
    if (t == ROM_gTileset_ViridianForest || t == ROM_gTileset_BerryForest)
        return 1;
    return t == ROM_gTileset_FuchsiaCity && (sc->where & 255) == 1 ? 2 : 0;
}
// Forest and Safari trees have a wider base and different palettes.
// The two rows of map cells use three independent columns of artwork.
static inline int wide_kind(int m, int type) {
    // The two rows use profiles 1,2,3 and 4,12,13 (left to right).
    // Profile 8 keeps the fence where a treetop overhangs it.
    static const u8 forest[] = {
        1, 3,                          // 28e..28f single tree
        1, 2, 3, 0, 0, 0, 3, 0,       // 290..297 overlapping crowns
        4, 12, 13, 0, 0, 0, 1, 0,     // 298..29f offset row
        1, 2, 3, 4, 12, 13};          // 2a0..2a5
    static const u8 safari[] = {
        1, 2, 3,                        // 2f5..2f7
        0, 0, 0, 0, 3, 4, 12, 13,
        0, 0, 0, 0, 13, 1, 2, 3,       // 300..307
        8, 8, 8, 1, 3, 4, 12, 13,
        0, 0, 0, 4, 13, 1, 2, 3,       // 310..317
        4, 12, 13, 0, 0, 4, 12, 13,
        1, 2, 3, 4, 0, 4, 12, 13,      // 320..327
        1, 2, 3, 1, 2, 3};
    if (type == 1)
        return (unsigned)(m - 0x28e) < sizeof forest ? forest[m - 0x28e] : 0;
    return (unsigned)(m - 0x2f5) < sizeof safari ? safari[m - 0x2f5] : 0;
}
static void broad_canopy(int safari) {
    static const u16 forest[][3] __attribute__((section(".data.forest"))) = {
        {0x2a3, 0x2a4, 0x2a5}, {0x2a0, 0x2a1, 0x2a2}, {0x288, 0x299, 0x28a}};
    static const u16 zone[][3] = {
        {0x30d, 0x30e, 0x30f}, {0x305, 0x306, 0x307}, {0x318, 0x319, 0x31a}, {0x308, 0x309, 0x30a}};
    int yellow = (u32)sc->layout->tilesets[1] == ROM_gTileset_BerryForest;
    fill32(ART(8), 0, 3 * 1024);
    for (int band = 0; band < (safari ? 4 : 3); band++)
        for (int j = 0; j < 3; j++) {
            const u8 *src = texture(safari ? zone[band][j] : forest[band][j]);
            for (int y = 0; y < 16; y++)
                for (int x = 0; x < 16; x++) {
                    int h = band * 16 + 15 - y - 4;
                    if (h < 0)
                        continue;
                    int off = abs_i(32 * j + 2 * x - 47);
                    int c = src[y * 16 + x];
                    int rgb = MEM16(RAM_gPlttBufferFaded + 2 * c);
                    int r = rgb & 31, g = (rgb >> 5) & 31, b = (rgb >> 10) & 31;
                    int leaf = (g > r + 1 || (yellow && g + 1 >= r)) && 5 * b <= 3 * g + 2;
                    if (safari ? (g > 14 && b * 3 > g * 2) || (band == 3 && !leaf) : !leaf)
                        c = 0;
                    if (h < 5 + ((off * off) >> 8))
                        c = 0;
                    if (h < 9 && off < 10)
                        c = 6;
                    ART(8 + j)[x * 64 + h] = c;
                }
        }
}
// Cut a recessed arch into two bottom-first bands of local cliff rock.
static __attribute__((noinline)) void arch(u8 *p, int height, int rim, int dark) {
    for (int x = 1; x < 8; x++) {
        int h = height - ((7 - x) * (7 - x) >> 3);
        for (int j = 0; j < h; j++) {
            u8 *row = p + (j ^ 15) * 16;
            row[x] = row[15-x] = x == 1 || j >= h - 2 || j < 2 ? rim : dark;
        }
    }
}
// On League maps the mailbox flank, second sign half and ferry
// siding are unused. They can hold three complete 48-pixel faces.
static const u8 masonry[] __attribute__((section(".data.masonry"))) = {131, 175, 203};
static __attribute__((noinline)) void scenery(void) {
    classify(FEATURES, outdoor, ((u32)sc->layout->tilesets[1] - ROM_gTileset_General) >> 3);
    fill32(ART(0), 0, 12 * 1024);
    canopy();
    // Pin the two shadows, then plain ground below overhanging roofs.
    tex(0x24);
    tex(0x25);
    tex(1);
    for (int j = 0; j < 256; j++) {
        int v = (j >> 4) - 8, x = j & 15;
        sc->tex[6][j ^ 15] = sc->tex[7][j] = 3 * v * v + x * x < 172 ? 14 : 13;
    }
    // One continuous rock face with a short lip. Keep the shifted
    // inner rock in a separate slot for the eight-pixel jump ledges.
    static const u16 bands[] __attribute__((section(".data.bands"))) = {0x35c, 0x351, 0x7c, 0x71};
    int island = (u32)sc->layout->tilesets[1] == ROM_gTileset_SeviiIslands123;
    for (int i = island ? 0 : 2; i < 4; i++)
        copy32(sc->tex[120 + i], texture(bands[i]), 256);
    // Kindle Road and Three Island use the Kanto stone even though
    // they share the secondary tileset used by the two mountains.
    int pale = WORLD->layoutId == 280 || WORLD->layoutId == 343;
    copy32(sc->tex[125], sc->tex[pale ? 120 : 122], 512);
    arch(sc->tex[125], 19, 0x1e, 0x15);
    const u8 *rock = sc->tex[122];
    for (int k = 0; k < 256; k++) {
        int y = k >> 4;
        sc->tex[124][k] = rock[(y < 4 ? 8 - y : y > 12 ? 24 - y : y) * 16 + ((k + 6) & 15)];
    }
    tuft();
    // The first renderer's flower patches occupied 12 by 7 field pixels.
    const u8 *petals = texture(4);
    for (int u = 0; u < 12; u++)
        for (int h = 0; h < 7; h++) {
            int c = petals[(14 - 2 * h) * 16 + divide(4 * u + 2, 3)];
            if (c != 13)
                ART(4)[(2 + u) * 64 + h] = c;
        }
    for (int i = 5; i <= 7; i++) {
        int m = i == 5 ? 0xe7 : i - 4;
        prop(i, m, m, 16);
    }
    if (sc->layout->tilesets[1] == (const struct Tileset *)ROM_gTileset_PalletTown)
        prop(8, 0x2ad, 0x2a5, 22);
    else if (!grove())
        prop(8, 5, 5, 16);
    // Neither League map has the two-piece sign. Reuse its first
    // slot for the pedestal and crown cut from the loaded tileset.
    if (league())
        prop(9, 0x29f, 0x2b6, 32);
    else
        prop(9, 0x168, 0x160, 23);
    prop(10, 0x169, 0x161, 23);
    // A narrow upright for the end of a fence, sampled from its real posts.
    for (int x = 5; x < 11; x++)
        for (int y = 0; y < 19; y++)
            ART(11)[64 * x + y] = ART(5)[64 * (x - 4) + (y * 13 >> 4) + 2];
    // Side profiles keep the board, post and box narrow when walking
    // past them. The front keeps the original writing and roof artwork.
    fill32(ART(-2), 0, 2048);
    static const u8 shape[] __attribute__((section(".sites_a"))) = {
        0x35,0x35,0x35,0x55,0x55,0x57,0x54,0x54,0x54,0x54,0x54,0x54,0x54,0x54,0x54,0x57,
        0x35,0x35,0x35,0x35,0x35,0x97,0x92,0x92,0x92,0x92,0x92,0x92,0x92,0x92,0x95,0x92,
        0x92,0x93,0x93,0x93,0x53,0x57
    };
    for (int i=0; i<38; i++) {
        int w = shape[i]>>4, y=i<16?i:i-16;
        for (int j = 0; j <= w; j++) {
            u8 *q = ART(i<16 ? -2 : -1)+64*(7-(w>>1)+j);
            q[y] = !j || j==w ? 0x27 : 0x20 | (shape[i]&15);
            q[63] = y+1;
        }
    }
    int type = grove();
    if (type)
        broad_canopy(type == 2);
    for (int i = 0; i < 12 * 16; i++) {
        u8 *col = ART(0) + 64 * i;
        int h = 60;
        while (h && !col[h - 1])
            h--;
        col[63] = h;
    }
    if (league()) {
        static const u8 wall[] __attribute__((section(".data.wall"))) = {0x9c,0x94,0x8c, 0xa0,0x98,0x8d, 0xa1,0x99,0x8e};
        for (int i = 0; i < 3; i++)
            for (int j = 0; j < 3; j++)
                copy32(sc->tex[masonry[i] + j], texture(0x200 + wall[i * 3 + j]), 256);
    }
    for (int face = 0; face < 4; face++) {
        u8 **p = SHOT->art[face];
        // On the X axis the tree is sampled across its two rows. On Y,
        // across its two columns. Render only one plane through each tree.
        for (int j = 0; j < 4; j++) {
            int near = face & 1 ? (j >> 1) == (face == 1) : (j & 1) == (face == 2);
            int half = face & 1 ? j & 1 : 1 - (j >> 1);
            p[1 + j] = near ? ART(half) : 0;
        }
        for (int j = 5; j <= 14; j++)
            p[j] = ART(j - 3);
        if (!(face & 1)) {
            p[9] = p[10] = ART(-2);
            if (!type && !league()) {
                if ((u32)sc->layout->tilesets[1] == ROM_gTileset_PalletTown)
                    p[11] = ART(-1);
                p[12] = p[13] = ART(-2);
            }
            p[14] = ART(5);
        }
        if (type)
            for (int k = 0; k < 6; k++) {
                int row = k >= 3, x = k - row * 3, slot = k < 4 ? k + 1 : k + 8;
                int visible = face & 1 ? row == (face == 3) : x == (face == 2 ? 2 : 0);
                p[slot] = visible ? ART(8 + (face & 1 ? x : 2 * row)) : 0;
            }
    }
}
static inline __attribute__((always_inline)) int decor(int m, int x, int y) {
    int type = grove();
    if (type) {
        int id = wide_kind(m, type);
        if (id)
            return id;
    }
    if (!type && (m == 5 || (sc->where == 3 && m == 0x2ad)))
        return 11;
    if (m >= 0x1c && m <= 0x1f)
        return 3 + (m & 1);
    if ((m >= 0x14 && m <= 0x17) || (m >= 0x24 && m <= 0x27))
        return 1 + (m & 1);
    if (m == 2 || m == 3)
        return m + 7;
    if (m == 0x168 || m == 0x169)
        return m - 0x168 + 12;
    if (m == 0xe7 || m == 0xe6)
        return 8;
    if (m >= 0xe8 && m <= 0xf9)
        return 14;
    if (m == 0xfc || m == 0xfd)
        return 14;
    if (m == 4)
        return 7;
    if (behavior(m) == 2)
        return 5 + ((x + y) & 1);
    return 0;
}
