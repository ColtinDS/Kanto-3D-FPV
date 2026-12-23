/* LeafGreen 1.1 field interface. Keep field text on the native BG0 layer. */
#define BG0_MAP 0x0600F800
#define GAME_REGS ((const volatile u16 *)RAM_IWRAM_START) /* sGpuRegBuffer, on every build */

#define VMAP ((const struct VMap *)RAM_VMap)
#define CAMERA ((const volatile s32 *)(RAM_VMap + 0x10)) /* gFieldCamera; x, y in words 4, 5 */

static inline s32 sin14(u32 a);

static void fast_copy(void *to, const void *from,
                      u32 bytes) { /* CpuFastSet; multiples of 32 bytes */
    register const void *r0 __asm__("r0") = from;
    register void *r1 __asm__("r1") = to;
    register u32 r2 __asm__("r2") = bytes >> 2;
    __asm__ volatile("swi 0xC" : "+r"(r0), "+r"(r1), "+r"(r2) : : "r3", "memory", "cc");
}

/* ---- the game's heap [malloc.c] ------------------------------------------------------------- */

struct Block {
    u16 used, magic;
    u32 size;
    struct Block *prev, *next;
};
#define HEAP ((struct Block *)RAM_gHeap)
#define HEAP_MAGIC 0xA3A3

/* The largest free block. */
static struct Block *heap_largest(void) {
    struct Block *b = HEAP, *best = 0;
    for (u32 i = 0; i < 256; i++) {
        if (b->magic != HEAP_MAGIC)
            return 0;
        if (!b->used && (!best || b->size > best->size))
            best = b;
        b = b->next;
        if (b <= HEAP || (u32)b >= RAM_gDecompressionBuffer)
            break;
    }
    return best;
}
/* Only between two frames of the main loop: it allocates too. */
static u8 *heap_take(u32 bytes) {
    struct Block *b = heap_largest();
    if (!b || b->size < bytes + 64)
        return 0;
    struct Block *n = (struct Block *)((u8 *)(b + 1) + b->size - bytes) - 1; /* its far end */
    n->used = 1;
    n->magic = HEAP_MAGIC;
    n->size = bytes;
    n->prev = b;
    n->next = b->next;
    if (n->next != HEAP)
        n->next->prev = n;
    b->next = n;
    b->size -= bytes + sizeof *n;
    return (u8 *)(n + 1);
}
static void heap_give(u8 *p, u32 bytes) {
    struct Block *b = HEAP, *const mine = (struct Block *)p - 1;
    for (u32 i = 0; b != mine; i++) { /* gone with a reset of the heap? */
        if (b->magic != HEAP_MAGIC || i == 256)
            return;
        b = b->next;
        if (b <= HEAP || (u32)b >= RAM_gDecompressionBuffer)
            return;
    }
    if (!b->used || b->magic != HEAP_MAGIC || b->size != bytes)
        return;
    // FreeInternal joins the neighbors on the same heap.
    ((void (*)(struct Block *, void *))ROM_FreeInternal_THUMB)(HEAP, p);
}

typedef void (*PaintFn)(const u32 *, const u32 *, u32, u32 *);
#define PAINT_WORDS 84
struct Events {
    u8 objects, doors, scripts, signs;
    const void *people;
    const struct Door {
        s16 x, y;
        u32 destination;
    } *door;
};
struct House {
    s16 x, y;
    u8 w, rows, code, center;
};
static void camera_at(s32 *x, s32 *y) {
    const s16 *pos = HERE;
    const s32 sx = CAMERA[4], sy = CAMERA[5]; /* pos moves on as a step starts */
    *x = pos[0] * 16 + 120 + (sx > 0 ? sx - 16 : sx < 0 ? sx + 16 : 0);
    *y = pos[1] * 16 + 120 + (sy > 0 ? sy - 16 : sy < 0 ? sy + 16 : 0);
}

/* ---- the camera ---------------------------------------------------------------------------- */

/* a * 2^shift / x for a < 2^16, x > 0, to 16 bits. */
static u32 over_(u32 a, u32 x, s32 shift) {
    s32 s = 36 - shift;
    while (x >= 1u << 21) {
        x >>= 1;
        s++;
    }
    while (x < 1u << 16) {
        x <<= 4;
        s -= 4;
    }
    while (x < 1u << 20) {
        x <<= 1;
        s--;
    }
    const u32 i = (x >> 13) - 128, f = x & 8191;
    const u32 r = RECIP[i], next = i == 127 ? 32768 : RECIP[i + 1];
    const u32 p = a * (r - ((r - next) * f >> 13));
    return s >= 0 ? p >> s : p << -s;
}
