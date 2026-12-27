/* Encode one inclusive tile range in 16 bits. Bits 0..9 select a tile,
 * 10..13 select its class, 14..15 give the number of additional tiles.
 * Class 7 selects a bank below 128 or an open cave mouth above it.
 * Common ranges come first. Closed story gates use different tiles. */
#define RANGE(kind, first, n) ((first) | ((kind) << 10) | (((n) - 1) << 14))
#define BANK(n) RANGE(7, n, 1)
static void classify(void) {
    static const u16 ranges[] = {
        BANK(0), RANGE(7, 0x0a9, 1),
        // Collision also marks the far side of exits through the trees.
        // These are ordinary ground tiles, even on the unreachable side.
        RANGE(8, 0x009, 1), RANGE(8, 0x010, 2), RANGE(8, 0x0d4, 1),
        RANGE(8, 0x0db, 3), RANGE(8, 0x0e4, 1), RANGE(8, 0x1e6, 1),
        RANGE(14, 0x00e, 2),
        // Treat a crown drawn over a path or a shoreline as an overlay.
        // Its full-height tree comes from the two rows to the south.
        RANGE(8, 0x10a, 2), RANGE(8, 0x255, 1), RANGE(8, 0x25d, 1),
        RANGE(12, 0x0fa, 1), RANGE(13, 0x0fb, 1),
        RANGE(6, 0x044, 3), RANGE(6, 0x04c, 3), RANGE(6, 0x05c, 3), RANGE(6, 0x064, 3),
        RANGE(6, 0x183, 3), RANGE(6, 0x188, 3), RANGE(6, 0x190, 3), RANGE(6, 0x1b5, 3),
        RANGE(6, 0x170, 2),
        // Class 3 marks raised outdoor ledges, including the end caps.
        RANGE(3, 0x06f, 1), RANGE(3, 0x083, 4), RANGE(3, 0x087, 1), RANGE(3, 0x08d, 3), RANGE(3, 0x096, 2), RANGE(3, 0x09e, 1),
        RANGE(3, 0x0b0, 2), RANGE(3, 0x0b8, 2), RANGE(3, 0x0c0, 2), RANGE(3, 0x0c8, 2),
        RANGE(1, 0x09f, 1), RANGE(1, 0x0af, 1), RANGE(1, 0x0b7, 1),
        RANGE(9, 0x0d6, 2), RANGE(1, 0x0de, 2), RANGE(1, 0x135, 2), RANGE(1, 0x13d, 3),
        RANGE(1, 0x146, 1), RANGE(1, 0x14d, 1), RANGE(1, 0x157, 1), RANGE(1, 0x1f0, 1),
        RANGE(1, 0x227, 1), RANGE(2, 0x0f0, 4), RANGE(2, 0x0f4, 4), RANGE(4, 0x068, 4), RANGE(4, 0x06c, 2), RANGE(4, 0x070, 4),
        RANGE(4, 0x075, 1), RANGE(4, 0x078, 4), RANGE(4, 0x07c, 2), RANGE(4, 0x080, 3), RANGE(4, 0x088, 1),
        RANGE(4, 0x08a, 1), RANGE(4, 0x090, 1), RANGE(4, 0x092, 1), RANGE(4, 0x098, 3),
        RANGE(4, 0x0a0, 3), RANGE(4, 0x0a8, 1), RANGE(4, 0x0aa, 1), RANGE(4, 0x0b2, 4),
        RANGE(4, 0x0ba, 2), RANGE(4, 0x1e4, 1), RANGE(4, 0x1f1, 4), RANGE(4, 0x1f5, 2), RANGE(4, 0x20f, 1),
        RANGE(4, 0x21e, 2),
        // Cliff rims on top of water and paths also need a single face.
        RANGE(4, 0x10f, 1), RANGE(4, 0x117, 1), RANGE(4, 0x11f, 1),
        RANGE(4, 0x217, 1), RANGE(4, 0x27a, 3),
        BANK(1),
        RANGE(2, 0x2aa, 2), RANGE(12, 0x2b2, 1), RANGE(13, 0x2ba, 1),
        RANGE(9, 0x284, 1), RANGE(1, 0x287, 1),
        BANK(2),
        RANGE(8, 0x2b8, 4), RANGE(4, 0x2bc, 1),
        RANGE(6, 0x2b5, 3), RANGE(1, 0x285, 3), RANGE(1, 0x28d, 1), RANGE(3, 0x28e, 2),
        RANGE(3, 0x295, 1),
        RANGE(4, 0x296, 2), RANGE(4, 0x29e, 1),
        BANK(4),
        // Both halves of Nugget Bridge, including the join in Cerulean.
        RANGE(15, 0x2c5, 1), RANGE(15, 0x2c7, 1), RANGE(15, 0x2cd, 1), RANGE(15, 0x2cf, 1),
        RANGE(15, 0x2df, 1), RANGE(15, 0x2ee, 2),
        RANGE(2, 0x288, 2), RANGE(11, 0x2fa, 1),
        RANGE(10, 0x2a3, 1), RANGE(11, 0x2a4, 1), RANGE(10, 0x2a5, 1), RANGE(11, 0x2a6, 1),
        RANGE(4, 0x305, 1),
        RANGE(1, 0x285, 2), RANGE(1, 0x2d5, 1), RANGE(1, 0x2d7, 1), RANGE(1, 0x2e9, 1),
        RANGE(3, 0x302, 1),
        BANK(5),
        // Route 12 rail end and dock cliff, then the overlapping Route 14 base.
        RANGE(2, 0x284, 1), RANGE(4, 0x2d0, 1), RANGE(11, 0x2e8, 1),
        RANGE(4, 0x34d, 1), RANGE(4, 0x358, 2),
        // Route 13's fence corners and connecting rails continue into Route 14's view.
        RANGE(1, 0x2d8, 1), RANGE(1, 0x2e0, 1), RANGE(2, 0x336, 2), RANGE(2, 0x33e, 2),
        RANGE(2, 0x34c, 1),
        BANK(6),
        RANGE(8, 0x299, 4), RANGE(8, 0x29d, 1),
        RANGE(4, 0x291, 4), RANGE(4, 0x295, 2),
        RANGE(1, 0x288, 2), RANGE(1, 0x2c3, 3),
        BANK(7),
        // The red uprights share a tile with the grass beside Cycling Road.
        RANGE(15, 0x323, 1), RANGE(15, 0x325, 1), RANGE(15, 0x32b, 1),
        RANGE(15, 0x32d, 1), RANGE(15, 0x333, 1), RANGE(15, 0x335, 1),
        RANGE(2, 0x353, 2), // Celadon pond fence corners
        RANGE(1, 0x32f, 1),
        BANK(8),
        // Fuchsia enclosure caps, rails and posts.
        RANGE(15, 0x338, 2), RANGE(15, 0x28f, 1), RANGE(15, 0x293, 4), RANGE(15, 0x29b, 2),
        RANGE(1, 0x29f, 1), RANGE(1, 0x2f4, 1), // Safari Zone shrubs
        RANGE(14, 0x310, 3), RANGE(8, 0x2ed, 2),
        RANGE(3, 0x28a, 1), RANGE(15, 0x28e, 1), RANGE(2, 0x33f, 1), RANGE(2, 0x336, 2),
        BANK(10),
        // Plinths, pillar behind a statue, crowns over grass, rock and masonry.
        RANGE(5, 0x29f, 1), RANGE(5, 0x2ef, 1), RANGE(5, 0x324, 1),
        RANGE(9, 0x297, 1), RANGE(14, 0x2b6, 1), RANGE(4, 0x2b7, 1), RANGE(8, 0x307, 1),
        // The overhead spans are overlays. Keep the path or water underfoot.
        RANGE(8, 0x2a9, 3), RANGE(8, 0x2b1, 3), RANGE(8, 0x2b9, 3), RANGE(8, 0x2bd, 3),
        RANGE(8, 0x325, 3), RANGE(8, 0x329, 3), RANGE(8, 0x32d, 3),
        // The Route 23 stonework starts below these four tree feet.
        RANGE(10, 0x2c0, 1), RANGE(11, 0x2c1, 1), RANGE(10, 0x2c2, 1), RANGE(11, 0x2c3, 1),
        RANGE(4, 0x2e3, 2), RANGE(4, 0x2ec, 3),
        RANGE(6, 0x2f0, 3), RANGE(6, 0x30f, 1), RANGE(1, 0x2c6, 2), RANGE(1, 0x2e8, 4),
        BANK(11),
        RANGE(8, 0x2e6, 2), RANGE(8, 0x2ee, 2), RANGE(8, 0x30e, 2), RANGE(8, 0x316, 2),
        RANGE(1, 0x30c, 2), RANGE(1, 0x318, 3), RANGE(1, 0x31c, 3), RANGE(1, 0x323, 1),
        RANGE(1, 0x325, 2), RANGE(1, 0x328, 3), RANGE(1, 0x32d, 3), RANGE(1, 0x33c, 1),
        RANGE(1, 0x346, 2), RANGE(2, 0x320, 1), RANGE(2, 0x322, 1), RANGE(2, 0x344, 2),
        BANK(58),
        RANGE(8, 0x281, 1), RANGE(14, 0x288, 3),
        BANK(34),
        RANGE(6, 0x283, 1), RANGE(8, 0x286, 2),
        RANGE(8, 0x281, 1), RANGE(14, 0x288, 3),
        RANGE(1, 0x2a7, 1),
        BANK(61), RANGE(7, 0x346, 1),
        RANGE(4, 0x396, 1), // Bond Bridge east beach
        // Two tree pairs flank the walkable forest opening.
        RANGE(11, 0x330, 1), RANGE(14, 0x331, 2), RANGE(10, 0x333, 1),
        RANGE(13, 0x338, 1), RANGE(14, 0x339, 2), RANGE(12, 0x33b, 1),
        RANGE(11, 0x340, 1), RANGE(10, 0x343, 1),
        RANGE(1, 0x2b9, 1), RANGE(1, 0x2bb, 2), RANGE(1, 0x329, 4), RANGE(1, 0x32d, 2), RANGE(2, 0x324, 1),
        RANGE(2, 0x326, 3), RANGE(5, 0x334, 4), RANGE(5, 0x33c, 4), RANGE(5, 0x345, 1),
        RANGE(5, 0x347, 1), RANGE(5, 0x34e, 2), RANGE(5, 0x351, 1), RANGE(5, 0x353, 3),
        RANGE(5, 0x359, 1), RANGE(5, 0x35b, 4), RANGE(5, 0x35f, 1), RANGE(5, 0x361, 2), RANGE(5, 0x36b, 2),
        RANGE(5, 0x370, 3), RANGE(3, 0x363, 4), RANGE(3, 0x367, 4), RANGE(3, 0x36f, 1),
        BANK(62),
        RANGE(8, 0x2c4, 2), RANGE(14, 0x2fb, 2),
        RANGE(1, 0x281, 4), RANGE(1, 0x285, 1), RANGE(1, 0x290, 1), RANGE(1, 0x298, 1), RANGE(1, 0x2a4, 3),
        RANGE(1, 0x2f0, 3), RANGE(1, 0x30a, 1), RANGE(4, 0x305, 2),
        BANK(63), RANGE(7, 0x358, 1),
        // The two stone posts and the sealed door at Dotted Hole
        // sit in front of the cliff. Never stack the cliff on them.
        RANGE(1, 0x32e, 1), RANGE(1, 0x367, 1), RANGE(1, 0x357, 1),
        RANGE(11, 0x304, 1), RANGE(10, 0x305, 1), RANGE(8, 0x306, 2), RANGE(8, 0x30e, 2),
        // The solitary tree is painted across three columns.
        RANGE(8, 0x35b, 3), RANGE(12, 0x360, 1), RANGE(13, 0x361, 1), RANGE(14, 0x362, 1),
        RANGE(10, 0x363, 1), RANGE(11, 0x364, 1), RANGE(14, 0x365, 1),
        // Two tree pairs flank the walkable forest opening.
        RANGE(11, 0x300, 1), RANGE(14, 0x301, 2), RANGE(10, 0x303, 1),
        RANGE(13, 0x308, 1), RANGE(14, 0x309, 2), RANGE(12, 0x30b, 1),
        RANGE(11, 0x310, 1), RANGE(10, 0x313, 1),
        RANGE(4, 0x34f, 1), RANGE(4, 0x356, 1),
        RANGE(1, 0x33f, 1), RANGE(4, 0x32f, 2), RANGE(4, 0x338, 1),
    };
    fill32(FEATURES, 0, 1024);
    int enabled = 1;
    for (u32 i = 0; i < sizeof ranges / sizeof ranges[0]; i++) {
        int v = ranges[i], first = v & 1023, kind = (v >> 10) & 15;
        if (kind == 7 && first < 128)
            enabled = !first || (u32)sc->layout->tilesets[1] == ROM_gTileset_General + 24 * first;
        else if (enabled)
            for (int j = 0; j <= (v >> 14); j++)
                FEATURES[first + j] = kind;
    }
}
#undef BANK
#undef RANGE
