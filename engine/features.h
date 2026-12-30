/* Expand only the common bank and the current secondary bank. Each
 * tileset descriptor is 24 bytes. Bank tags are in units of eight.
 * Indoors the spare outdoor tree slot holds the 1024 classifications. */
#include "surfaces.h"
#define FITTINGS ((u8 *)sc->tex + 143 * 256)
static __attribute__((noinline)) void classify(u8 *out, const u8 *p, unsigned bank) {
    fill32(out, 0, 1024);
    for (; p[1];) {
        int tag = *p++;
        int size = *p++;
        const u8 *end = p + size;
        if (!tag || tag == bank) {
            u8 *to = out + (tag && tag != 32 * 3 ? 640 : 0);
            while (p < end) {
                unsigned v = *p++;
                to += v & 7;
                unsigned spec = codes[v >> 3];
                if (!spec)
                    spec = *p++;
                if (spec >= 160)
                    to += spec - 152;
                else
                    for (unsigned n = 0; n <= (spec & 3); n++)
                        *to++ = spec >> 2;
            }
        }
        p = end;
    }
}
