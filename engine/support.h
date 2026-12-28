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
static inline __attribute__((always_inline)) void copy32(void *d, const void *s, u32 bytes) {
    if (!(bytes & 31)) {
        fast_copy(d, s, bytes);
        return;
    }
    volatile u32 *o = d;
    const u32 *i = s;
    for (bytes >>= 2; bytes; bytes--)
        *o++ = *i++;
}
static __attribute__((always_inline)) void fill32(void *d, u32 v, u32 bytes) {
    volatile u32 *o = d;
    for (bytes >>= 2; bytes; bytes--)
        *o++ = v;
}
/* Both the skyline and every turn step use multiples of 512 angle units.
 * Keep just the samples the camera can actually reach. */
static const s16 SIN[33] __attribute__((section(".sites_a"))) = {
    0, 804, 1606, 2404, 3196, 3981, 4756, 5520,
    6270, 7005, 7723, 8423, 9102, 9760, 10394, 11003,
    11585, 12140, 12665, 13160, 13623, 14053, 14449, 14811,
    15137, 15426, 15679, 15893, 16069, 16207, 16305, 16364,
    16384};
static int divide(int a, int b) {
    register int r0 __asm__("r0") = a;
    register int r1 __asm__("r1") = b;
    __asm__ volatile("swi 6" : "+r"(r0), "+r"(r1)::"r2", "r3", "cc");
    return r0;
}
static __attribute__((noinline)) s32 sin14(u32 a) {
    u32 i = a >> 9;
    int p = SIN[(i & 32) ? 32 - (i & 31) : (i & 31)];
    return (i & 64) ? -p : p;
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
