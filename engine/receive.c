/* Mystery Gift buffer handler. All transfers are volatile.
   The game copies each packet into the first KiB of gDecompressionBuffer.
   The next two KiB hold the receiver and its state until handoff. */
#include "target.h"
#include "size.h"
typedef unsigned int u32;
typedef unsigned char u8;
typedef unsigned short u16;
#define WORD(a) (*(volatile u32 *)(a))
#define HALF(a) (*(volatile u16 *)(a))
struct State {
    u32 *dest;
    u32 offset, check;
};
#define S ((volatile struct State *)RAM_gDecompressionBuffer_2048)
#define IN ((const volatile u32 *)RAM_gDecompressionBuffer)
static inline void unpack(const void *src, u32 dest) {
    register const void *r0 __asm__("r0") = src;
    register u32 r1 __asm__("r1") = dest;
    __asm__ volatile("swi 0x110000" : "+r"(r0), "+r"(r1)::"r2", "r3", "memory", "cc");
}
__attribute__((section(".entry"))) u32 receive(u32 *param, const u8 *sb2, const u8 *sb1) {
    *param = 0xffffffff;
    if (WORD(0x080000ac) != GAME_CODE || *(volatile u8 *)0x080000bc != GAME_REVISION)
        return 1;
    if (IN[0] != 0xe51ff004) {
        S->offset = 0;
        S->check = 0;
        S->dest = 0;
        /* The retail allocator can assert on failure. Check its circular
           list for a sufficiently large free block before calling it. */
        u32 head = WORD(RAM_sHeapStart), block = head;
        for (;;) {
            if (block < RAM_gHeap || block > 0x0201bff0 || (block & 3) ||
                HALF(block + 2) != 0xa3a3 || WORD(block + 4) > 0x0201bff0 - block)
                return 1;
            if (!HALF(block) && WORD(block + 4) >= HEAPSIZE)
                break;
            u32 next = WORD(block + 12);
            if (next <= block)
                return 1;
            block = next;
        }
        S->dest = ((u32 * (*)(u32)) ROM_Alloc_THUMB)(HEAPSIZE);
        if (S->dest)
            *param = 0;
        return 1;
    }
    u32 *dest = S->dest, pos = S->offset;
    u32 n = IN[3];
    if ((u32)dest < 0x02000010 || (u32)dest > RAM_gDecompressionBuffer - HEAPSIZE ||
        ((u32)dest & 3) || pos > TOTAL || IN[2] != pos || (pos & 3))
        return 1;
    if (pos == TOTAL) {
        if (S->check != CHECKSUM || n != 0)
            return 1;
        /* The normal game startup handles the Continue menu. */
        WORD(0x04000208) = 0;
        WORD(0x04000200) = 0;
        HALF(0x040000ba) = HALF(0x040000c6) = HALF(0x040000d2) = HALF(0x040000de) = 0;
        HALF(0x04000084) = 0;
        HALF(0x04000000) = 0x80;
        unpack(dest, RAM_sMapTilesBackup);
        unpack(dest + SPLIT / 4, RAM___malloc_av__532);
        ((void (*)(void))RAM_sMapTilesBackup)();
        for (;;) {
        }
    }
    if (!n || n > 1008 || (n & 3) || pos + n > TOTAL)
        return 1;
    u32 sum = S->check;
    for (u32 i = 0; i < n / 4; i++) {
        u32 x = IN[4 + i];
        u32 at = pos + 4 * i;
        dest[at / 4] = x;
        sum = sum * 31 + x;
    }
    S->check = sum;
    S->offset = pos + n;
    *param = pos + n;
    if (pos + n == TOTAL && sum != CHECKSUM)
        *param = 0xfffffffe;
    return 1;
}
