/* A TV occupies one cabinet. The map stores the screen and controls at
 * 0x35, the stand on the row below, and a thin top edge on the row above.
 * Room textures 116..118 are free while the outdoor terrain table is idle.
 * The side and rear textures have no screen. See .normal_face in rays.s. */
#define TV_FRONT 116
static inline __attribute__((always_inline)) int television(void) {
    u8 *front = sc->tex[TV_FRONT];
    const u8 *screen = texture(0x35);
    const u8 *stand = texture(0x3d);
    copy32(front, screen + 5 * 16, 11 * 16);
    copy32(front + 11 * 16, stand, 5 * 16);
    for (int i = 0; i < 256; i++) {
        int x = i & 15, y = i >> 4;
        int shade = x == 0 || x == 15 || y == 10 || y == 15 ? 1 : !y ? 10 : y < 10 ? 2 : 3;
        sc->tex[TV_FRONT + 1][i] = shade;
        sc->tex[TV_FRONT + 2][i] =
            x >= 3 && x < 13 && (y == 3 || y == 5 || y == 7) ? 1 : shade;
    }
    return TV_FRONT + 1 + (16 << 8);
}
