/* Map layout and tile math from Kanto 3D. Shared by the four English revisions. */
#define HERE ((const s16 *)MEM32(RAM_gSaveBlock1Ptr))
#define MAPID (HERE + 2)
#define PRIMARY_TILES 640
#define REG16 IO
#define REG32 IO32
#define REG_DISPCNT IO(0)
#define REG_BG2CNT IO(12)
#define REG_VCOUNT IO(6)
#define REG_DMA0CNT_H IO(0xba)
#define OAM ((volatile u16 *)0x07000000)
#define BG_PAL ((volatile u16 *)0x05000000)
extern const u32 hot_paint[];
#define __live_start hot_paint
struct Tileset {
    u8 isCompressed, isSecondary, pad[2];
    const void *tiles;
    const void *palettes;
    const u16 *metatiles;
    const void *callback;
    const u32 *attributes;
};
struct Layout {
    s32 width, height;
    const u16 *border, *map;
    const struct Tileset *tilesets[2];
    u8 borderW, borderH;
};
struct MapHeader {
    const struct Layout *layout;
    const struct Events *events;
    const void *scripts, *connections;
    u16 music, layoutId;
    u8 section, cave, weather, type;
};
struct VMap {
    s32 w, h;
    u16 *map;
};
static __attribute__((noinline)) void copy32(void *d, const void *s, u32 bytes) {
    volatile u32 *o = d;
    const u32 *i = s;
    for (bytes >>= 2; bytes; bytes--)
        *o++ = *i++;
}
static __attribute__((noinline)) void fill32(void *d, u32 v, u32 bytes) {
    volatile u32 *o = d;
    for (bytes >>= 2; bytes; bytes--)
        *o++ = v;
}
static __attribute__((noinline)) u32 mix(u32 a, u32 b, u32 t) { /* t of 32 parts b */
    u32 r = 0;
    for (u32 s = 0; s < 15; s += 5)
        r |= ((((a >> s) & 31) * (32 - t) + ((b >> s) & 31) * t + 16) >> 5) << s;
    return r;
}
/* A quarter of a turn, reflected for the other quadrants. */
static const s16 SIN[65] = {
    0,     402,   804,   1205,  1606,  2006,  2404,  2801,  3196,  3590,  3981,  4370,  4756,
    5139,  5520,  5897,  6270,  6639,  7005,  7366,  7723,  8076,  8423,  8765,  9102,  9434,
    9760,  10080, 10394, 10702, 11003, 11297, 11585, 11866, 12140, 12406, 12665, 12916, 13160,
    13395, 13623, 13842, 14053, 14256, 14449, 14635, 14811, 14978, 15137, 15286, 15426, 15557,
    15679, 15791, 15893, 15986, 16069, 16143, 16207, 16261, 16305, 16340, 16364, 16379, 16384};
static int divide(int a, int b) {
    register int r0 __asm__("r0") = a;
    register int r1 __asm__("r1") = b;
    __asm__ volatile("swi 6" : "+r"(r0), "+r"(r1)::"r2", "r3", "cc");
    return r0;
}
// Identical to the rounded 16-bit table. Generate it once per camera
// allocation so that the persistent image need not carry the 256 bytes.
static u16 *RECIP;
static __attribute__((noinline)) void make_table(u16 *out) {
    RECIP = out;
    out[0] = 65535;
    for (int i = 129; i < 256; i++)
        out[i - 128] = divide(8388608 + (i >> 1), i);
}
static __attribute__((noinline)) int qsin(u32 i) {
    int p = SIN[(i & 64) ? 64 - (i & 63) : (i & 63)];
    return (i & 128) ? -p : p;
}
static inline s32 sin14(u32 a) {
    int i = a >> 8, p = qsin(i);
    return p + (((qsin(i + 1) - p) * (int)(a & 255)) >> 8);
}
#define NO_META 1023
static int wrap(int a, int b) {
    register int r0 __asm__("r0") = a;
    register int r1 __asm__("r1") = b;
    __asm__ volatile("swi 6" : "+r"(r0), "+r"(r1)::"r2", "r3", "cc");
    return r1 < 0 ? r1 + b : r1;
}
static u16 edge_tile(const struct Layout *l, int x, int y) {
    if (!l->borderW || !l->borderH)
        return 0;
    return l->border[wrap(y - 7, l->borderH) * l->borderW + wrap(x - 7, l->borderW)] & 1023;
}
