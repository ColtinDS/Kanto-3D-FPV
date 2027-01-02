/* Expand only the common bank and the current secondary bank. Each
 * tileset descriptor is 24 bytes. Bank tags are in units of eight.
 * Indoors the spare outdoor tree slot holds the 1024 classifications. */
#include "surfaces.h"
#define FITTINGS ((u8 *)sc->tex + 143 * 256)
// Thumb-1 decoder in surfaces.inc. The host packer checks every expanded
// byte. Only these two streams and the 32-byte dictionary are resident.
extern void unpack_surfaces(u8 *out, const u8 *p, unsigned bank, const u8 *dict);
#define classify(out, p, bank) unpack_surfaces(out, p, bank, codes)
