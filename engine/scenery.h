/* Scenery is generated from the active tiles and palette. A column is
 * stored bottom first, with its occupied height in byte 63. Transparent
 * texels reveal the actual ground, sky or another object behind them. */
#define ART(n) ((u8 *)sc->tex + (135 + (n) * 4) * 256)
#define SKY ((u8 *)sc->tex + 183 * 256)
// A plant uses palette zero over a different floor in each room.
static __attribute__((section(".tables.code"), noinline)) void prop(int id, int bottom, int top, int height) {
    const u8 *a = texture(bottom), *b = texture(top);
    for (int h = 0; h < height; h++) {
        const u8 *row = (h < 16 ? a : b) + ((15 - h) & 15) * 16;
        for (int x = 0; x < 16; x++) {
            int c = row[x];
            if (id ? (unsigned)(c - 8) < 8 : c >= 16)
                c = 0;
            ART(id)[64 * x + h] = c;
        }
    }
}
// A room has no sky. Extend the ceiling above the wall rather than
// projecting the pitch-black off-map tile all the way to the horizon.
static __attribute__((noinline)) int room(void) {
    return sc->inside && sc->layout->tilesets[0] == (const struct Tileset *)ROM_gTileset_Building;
}
static void panorama(void) {
    if (sc->inside) {
        int cave = WORLD->type == 4;
        int top = cave ? 0x1062 : 0x5ef7, base = cave ? 0x2106 : 0x739c;
        for (int i = 1; i < 12; i++)
            SHOT->sky[i] = mix(top, base, i * 3 > 32 ? 32 : i * 3);
        for (int y = 0; y < 32; y++)
            SKY[y] = (1 + (y >> 2)) * 16;
        if (room()) {
            // Use the standard two-tile plant as the source for both placements.
            // Release these samples and rewind so wall textures still occupy
            // the three pinned slots. Map cells cache their bare floors later.
            fill32(ART(0), 0x20202020, 1024);
            prop(0, 0x4f, 0x47, 32);
            sc->next = sc->slot[0x4f] = sc->slot[0x47] = 0;
            for (int face = 0; face < 4; face++)
                SHOT->art[face][1] = ART(0);
            // Blank border panels in the general indoor tileset. Start
            // with the same wall and baseboard as the back of a room.
            const u8 *upper = texture(0x20);
            const u8 *base = texture(0x28);
            u8 *side = texture(8);
            for (int v = 0; v < 16; v++)
                for (int x = 0; x < 16; x++)
                    side[v * 16 + x] =
                        v < 3 ? upper[(v + 3) * 16 + x] : base[(v < 10 ? 5 : v) * 16 + x];
        }
        return;
    }
    static const u16 sky[] = {0,      0x7ea9, 0x7ecc, 0x7eee, 0x7f10, 0x7f33,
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
            if (v <= 1 &&
                (k * k + 3 * v * v < 19 || (k + 4) * (k + 4) + 3 * (v - 1) * (v - 1) < 7 ||
                 (k - 2) * (k - 2) + 2 * (v + 1) * (v + 1) < 14))
                c = v < 1 ? 7 : 8;
            SKY[x * 32 + y] = c * 16;
        }
    }
}
static void canopy(void) {
    const int pieces[] = {0x26, 0x27, 0x1e, 0x1f, 0xe, 0xf};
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
    static const u16 safari[][3] = {
        {0x305, 0x306, 0x307}, {0x30b, 0x306, 0x30c}, {0x2f5, 0x2f6, 0x2f7},
        {0x320, 0x321, 0x322}, {0x2fd, 0x2fe, 0x2ff}, {0x31d, 0x31e, 0x31f},
        {0x318, 0x319, 0x31a}, {0x30d, 0x30e, 0x30f}, {0x325, 0x326, 0x327}};
    if (type == 1) {
        if ((unsigned)(m - 0x290) < 3)
            return 1 + m - 0x290;
        if ((unsigned)(m - 0x2a0) < 3)
            return 1 + m - 0x2a0;
        if ((unsigned)(m - 0x298) < 3)
            return 4 + m - 0x298;
        if ((unsigned)(m - 0x2a3) < 3)
            return 4 + m - 0x2a3;
    } else {
        if (m == 0x2fc)
            return 3;
        if (m == 0x304 || m == 0x323)
            return 6;
        for (int r = 0; r < 9; r++)
            for (int c = 0; c < 3; c++)
                if (m == safari[r][c])
                    return (r < 4 ? 1 : 4) + c;
    }
    return 0;
}
static void broad_canopy(int safari) {
    static const u16 forest[][3] = {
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
static __attribute__((noinline)) void scenery(void) {
    classify();
    fill32(ART(0), 0, 12 * 1024);
    canopy();
    // Pin the two shadows, then plain ground below overhanging roofs.
    tex(0x24);
    tex(0x25);
    tex(1);
    for (int i = 0; i < 2; i++)
        for (int v = 0; v < 16; v++)
            for (int x = 0; x < 16; x++) {
                int dx = i ? x : 15 - x;
                sc->tex[6 + i][v * 16 + x] = 3 * (v - 8) * (v - 8) + dx * dx < 172 ? 14 : 13;
            }
    // One continuous rock face with a short lip. Keep the shifted
    // inner rock in a separate slot for the eight-pixel jump ledges.
    static const u16 bands[] = {0x35c, 0x351, 0x7c, 0x71};
    int island = (u32)sc->layout->tilesets[1] == ROM_gTileset_SeviiIslands123;
    for (int i = island ? 0 : 2; i < 4; i++)
        copy32(sc->tex[120 + i], texture(bands[i]), 256);
    const u8 *rock = sc->tex[122];
    for (int y = 0; y < 16; y++)
        for (int x = 0; x < 16; x++)
            sc->tex[124][y * 16 + x] = rock[(y < 4 ? 8 - y : y > 12 ? 24 - y : y) * 16 + ((x + 6) & 15)];
    tuft();
    // The first renderer's flower patches occupied 12 by 7 field pixels.
    const u8 *petals = texture(4);
    for (int u = 0; u < 12; u++)
        for (int h = 0; h < 7; h++) {
            int c = petals[(14 - 2 * h) * 16 + divide(4 * u + 2, 3)];
            if (c != 13)
                ART(4)[(2 + u) * 64 + h] = c;
        }
    prop(5, 0xe7, 0xe7, 16);
    prop(6, 2, 2, 16);
    prop(7, 3, 3, 16);
    if (sc->layout->tilesets[1] == (const struct Tileset *)ROM_gTileset_PalletTown)
        prop(8, 0x2ad, 0x2a5, 22);
    else if (!grove())
        prop(8, 5, 5, 16);
    prop(9, 0x168, 0x160, 23);
    prop(10, 0x169, 0x161, 23);
    // A narrow upright for the end of a fence, sampled from its real posts.
    for (int x = 5; x < 11; x++)
        for (int y = 0; y < 19; y++)
            ART(11)[64 * x + y] = ART(5)[64 * (x - 4) + (y * 13 >> 4) + 2];
    // Side profiles keep the board, post and box narrow when walking
    // past them. The front keeps the original writing and roof artwork.
    fill32(ART(-2), 0, 2048);
    for (int k = 0; k < 2; k++)
        for (int x = 0; x < 16; x++) {
            int end = k ? 22 : 16;
            u8 *p = ART(k - 2) + x * 64;
            for (int y = 0; y < end; y++) {
                int edge = abs_i(2 * x - 15);
                int width = y < (k ? 5 : 3) ? 3 : k ? (y > 19 ? 5 : 9) : 5;
                if (edge > width)
                    continue;
                p[y] = edge == width || y == 5 || y == end - 1 ? 0x27
                       : y < 5                                 ? 0x25
                       : k                                     ? (y > 16    ? 0x23
                                                                  : y == 14 ? 0x25
                                                                            : 0x22)
                                                               : 0x24;
                p[63] = y + 1;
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
            if (!type) {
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
static __attribute__((noinline)) int decor(int m, int x, int y) {
    int type = grove();
    if (type) {
        int id = wide_kind(m, type);
        if (id)
            return id <= 4 ? id : id + 7;
        if (type == 2 && (m == 0xe6 || (unsigned)(m - 0x308) < 3))
            return 8;
    }
    int primary = sc->layout->tilesets[1] == (const struct Tileset *)ROM_gTileset_PalletTown;
    if (!primary && !type && m == 5)
        return 11;
    if (primary) {
        if (m == 0x2ad)
            return 11;
        if (m == 0x284)
            return 8;
        if (m == 0x2aa || m == 0x2ab)
            return 14;
        if (m == 0x2ba)
            m = 0x1f;
        if (m == 0x2b2)
            m = 0x1e;
    }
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
    if ((bank(m)->attributes[index_of(m)] & 255) == 2)
        return 5 + ((x + y) & 1);
    return 0;
}
