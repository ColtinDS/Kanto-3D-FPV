/* Encode one inclusive tile range in 16 bits. Bits 0..9 select a tile,
 * 10..12 select its class, 13..15 give the number of additional tiles.
 * Class 7 changes the active secondary bank. Keep common ranges first. */
#define FEATURES ((u8 *)sc->tex[116])
#define RANGE(kind, first, n) ((first) | ((kind) << 10) | (((n) - 1) << 13))
#define BANK(n) RANGE(7, n, 1)
static void classify(void) {
    static const u16 ranges[] = {
        BANK(0),
        RANGE(6, 0x044, 3), RANGE(6, 0x04c, 3), RANGE(6, 0x05c, 3), RANGE(6, 0x064, 3),
        RANGE(6, 0x183, 3), RANGE(6, 0x188, 3), RANGE(6, 0x190, 3), RANGE(6, 0x1b5, 3),
        RANGE(6, 0x170, 2),
        // Class 3 marks raised outdoor ledges, including the end caps.
        RANGE(3, 0x06f, 1), RANGE(3, 0x083, 5), RANGE(3, 0x08d, 3), RANGE(3, 0x096, 2), RANGE(3, 0x09e, 1),
        RANGE(3, 0x0b0, 2), RANGE(3, 0x0b8, 2), RANGE(3, 0x0c0, 2), RANGE(3, 0x0c8, 2),
        RANGE(1, 0x09f, 1), RANGE(1, 0x0af, 1), RANGE(1, 0x0b7, 1),
        RANGE(1, 0x0d6, 2), RANGE(1, 0x0de, 2), RANGE(1, 0x135, 2), RANGE(1, 0x13d, 3),
        RANGE(1, 0x146, 1), RANGE(1, 0x14d, 1), RANGE(1, 0x157, 1), RANGE(1, 0x1f0, 1),
        RANGE(1, 0x227, 1), RANGE(2, 0x0f0, 8), RANGE(4, 0x068, 6), RANGE(4, 0x070, 4),
        RANGE(4, 0x075, 1), RANGE(4, 0x078, 6), RANGE(4, 0x080, 3), RANGE(4, 0x088, 1),
        RANGE(4, 0x08a, 1), RANGE(4, 0x090, 1), RANGE(4, 0x092, 1), RANGE(4, 0x098, 3),
        RANGE(4, 0x0a0, 3), RANGE(4, 0x0a8, 1), RANGE(4, 0x0aa, 1), RANGE(4, 0x0b2, 4),
        RANGE(4, 0x0ba, 2), RANGE(4, 0x1e4, 1), RANGE(4, 0x1f1, 6), RANGE(4, 0x20f, 1),
        RANGE(4, 0x21e, 2),
        // Cliff rims on top of water and paths also need a single face.
        RANGE(4, 0x10f, 1), RANGE(4, 0x117, 1), RANGE(4, 0x11f, 1),
        RANGE(4, 0x217, 1), RANGE(4, 0x27a, 3),
        BANK(1),
        RANGE(1, 0x284, 1), RANGE(1, 0x287, 1), RANGE(1, 0x2ad, 1),
        BANK(2),
        RANGE(6, 0x2b5, 3), RANGE(1, 0x285, 3), RANGE(1, 0x28d, 1), RANGE(3, 0x28e, 2),
        RANGE(3, 0x295, 1),
        RANGE(4, 0x296, 2), RANGE(4, 0x29e, 1),
        BANK(4),
        RANGE(4, 0x305, 1),
        RANGE(1, 0x285, 2), RANGE(1, 0x2d5, 1), RANGE(1, 0x2d7, 1), RANGE(1, 0x2e9, 1),
        RANGE(3, 0x302, 1),
        BANK(5),
        RANGE(4, 0x34d, 1), RANGE(4, 0x358, 2),
        // Route 13's fence corners and connecting rails continue into Route 14's view.
        RANGE(1, 0x2d8, 1), RANGE(1, 0x2e0, 1), RANGE(2, 0x336, 2), RANGE(2, 0x33e, 2),
        RANGE(2, 0x34c, 1),
        BANK(6),
        RANGE(4, 0x291, 6),
        RANGE(1, 0x288, 2), RANGE(1, 0x2c3, 3),
        BANK(7),
        RANGE(2, 0x353, 2), // Celadon pond fence corners
        RANGE(1, 0x32f, 1),
        BANK(8),
        RANGE(1, 0x29f, 1), RANGE(1, 0x2f4, 1), // Safari Zone shrubs
        RANGE(3, 0x28a, 1), RANGE(1, 0x28e, 1), RANGE(2, 0x33f, 1), RANGE(2, 0x336, 2),
        BANK(10),
        RANGE(4, 0x2e3, 2), RANGE(4, 0x2ec, 3),
        RANGE(6, 0x2f0, 3), RANGE(6, 0x30f, 1), RANGE(1, 0x2c6, 2), RANGE(1, 0x2e8, 4),
        BANK(11),
        RANGE(1, 0x30c, 2), RANGE(1, 0x318, 3), RANGE(1, 0x31c, 3), RANGE(1, 0x323, 1),
        RANGE(1, 0x325, 2), RANGE(1, 0x328, 3), RANGE(1, 0x32d, 3), RANGE(1, 0x33c, 1),
        RANGE(1, 0x346, 2), RANGE(2, 0x320, 1), RANGE(2, 0x322, 1), RANGE(2, 0x344, 2),
        BANK(34),
        RANGE(1, 0x2a7, 1),
        BANK(61),
        RANGE(1, 0x2b9, 1), RANGE(1, 0x2bb, 2), RANGE(1, 0x329, 6), RANGE(2, 0x324, 1),
        RANGE(2, 0x326, 3), RANGE(5, 0x334, 4), RANGE(5, 0x33c, 4), RANGE(5, 0x345, 1),
        RANGE(5, 0x347, 1), RANGE(5, 0x34e, 2), RANGE(5, 0x351, 1), RANGE(5, 0x353, 3),
        RANGE(5, 0x359, 1), RANGE(5, 0x35b, 5), RANGE(5, 0x361, 2), RANGE(5, 0x36b, 2),
        RANGE(5, 0x370, 3), RANGE(3, 0x363, 8), RANGE(3, 0x36f, 1),
        BANK(62),
        RANGE(1, 0x281, 5), RANGE(1, 0x290, 1), RANGE(1, 0x298, 1), RANGE(1, 0x2a4, 3),
        RANGE(1, 0x2f0, 3), RANGE(1, 0x30a, 1), RANGE(4, 0x305, 2),
        BANK(63),
        RANGE(4, 0x34f, 1), RANGE(4, 0x356, 1),
        RANGE(1, 0x33f, 1), RANGE(4, 0x32f, 2), RANGE(4, 0x338, 1),
    };
    fill32(FEATURES, 0, 1024);
    int enabled = 1;
    for (u32 i = 0; i < sizeof ranges / sizeof ranges[0]; i++) {
        int v = ranges[i], first = v & 1023, kind = (v >> 10) & 7;
        if (kind == 7)
            enabled = !first || (u32)sc->layout->tilesets[1] == ROM_gTileset_General + 24 * first;
        else if (enabled)
            for (int j = 0; j <= (v >> 13); j++)
                FEATURES[first + j] = kind;
    }
}
#undef BANK
#undef RANGE
