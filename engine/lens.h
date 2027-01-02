/* Input, presentation and lifecycle. Never write a player or event position. */
static const u8 axes[4] = {RIGHT, DOWN, LEFT, UP};
static __attribute__((noinline)) void eat(u16 mask) {
    FRESH &= ~mask;
    HELD &= ~mask;
    MEM16(MAIN + 0x30) &= ~mask;
}
static __attribute__((noinline)) int facing(void) {
    int d = ((u8 (*)(void))ROM_GetPlayerFacingDirection_THUMB)();
    // Two bits per native direction: none, south, north, west, east.
    return (0xb4u >> ((d & 7) * 2)) & 3;
}
static u8 waitForUnlock;
static u8 alignOnArrival;
__attribute__((minsize)) static inline void lens_input(void) {
    int keys = HELD;
    // 0..15 gives SELECT priority. 16..24 feeds a full native turn
    // and step, 255 consumes the shoulder until release. Only finish a
    // deliberate solo press (at least nine ticks) when no new key is down.
    if (!(keys & R) && (keys || (unsigned)(debounce - 9) >= 15))
        debounce = 0;
    if (LOCKED) {
        debounce = 255;
        return;
    }
    waitForUnlock = 0;
    if (!field())
        return;
    if ((keys & R) && (FRESH & SELECT)) {
        alignOnArrival = wanted = !wanted;
        debounce = 255;
        eat(SELECT | R);
        return;
    }
    // Let Start open the native field menu.
    if (FRESH & START)
        return;
    if (!sc)
        return;
    // Never finish a delayed sidestep after releasing a direction or both
    // shoulders. Leave the consumed chord latched until R is released.
    if (debounce < 24) {
        if (keys & (L | 0xf0))
            debounce = 0;
        else if ((keys & R) | debounce)
            debounce++;
    }
    int swing = ((keys >> 4) & 1) - ((keys >> 5) & 1);
    int side = keys & L ? (keys & R ? 0 : -1) : (unsigned)(debounce - 16) <= 8;
    int turn = swing && swing != turning;
    turning = swing;
    if (turn)
        desired += swing * 16384;
    int head = desired >> 14;
    int delta = (s16)(desired - look);
    look += clamp(delta, -1536, 1536);
    int away = facing() != head;
    // Only field presses are translated. Script and menu keys pass through.
    eat(0xf0 | L | R | (away || delta ? A : 0));
    int dir = head;
    if (!delta && (keys & (UP | DOWN)) == UP)
        dir = head;
    else if (!delta && (keys & (UP | DOWN)) == DOWN)
        dir += 2;
    else if (!delta && side)
        dir += side;
    else if (!away || (!turn && (swing || delta)) || MEM8(RAM_gPlayerAvatar_2))
        return;
    HELD |= axes[dir & 3];
}
static __attribute__((noinline)) void exit_view(void) {
    if (visible && (VC == FIELD_VBL || CB2 == FIELD_CB)) {
        REG_DISPCNT = GAME_REGS[0];
        REG_BG2CNT = GAME_REGS[6];
        REG16(0x50) = GAME_REGS[0x28];
        for (int i = 0; i < 16; i++)
            BG_PAL[i * 16] = MEM16(RAM_gPlttBufferFaded + i * 32);
    }
    visible = complete = 0;
    heap_give((u8 *)SHOT, SHOT_BYTES);
    heap_give((u8 *)sc, SCENE_BYTES);
    sc = 0;
}
static inline void view_init(void) {
    if (!sc) {
        sc = (struct Camera3 *)heap_take(SCENE_BYTES);
        if (!sc)
            return;
        SHOT = (struct Shot *)heap_take(SHOT_BYTES);
        if (!SHOT) {
            heap_give((u8 *)sc, SCENE_BYTES);
            sc = 0;
            return;
        }
    }
    struct Camera3 *s = sc;
    // A connected map changes the coordinate origin, not the viewing angle.
    // Retain the last completed frame until the first new projection is ready.
    complete = 0;
    if (!visible) {
        // Match the trainer once on activation or after the exit animation,
        // before projecting the first view or translating the next step.
        if (alignOnArrival) {
            look = desired = facing() << 14;
            alignOnArrival = 0;
        }
        turning = 0;
        s->shown = 0;
    }
    s->layout = WORLD->layout;
    s->where = *MAPID;
    // The S.S. Anne approach is a separate map with the outdoor harbor tileset.
    // The summit is open air even though its map type is cave.
    int outside = WORLD->type <= 3 || WORLD->layoutId == 118 || WORLD->layoutId == 281;
    s->inside = !outside && WORLD->layoutId != 123 && WORLD->layoutId != 315;
    // Retain local tileset handling on the three roofs and Navel Rock.
    int id = WORLD->layoutId;
    if (id == 187 || id == 197 || id == 306 || id == 345)
        s->inside = 2;
    // Tileset descriptors have a 24-byte stride. Cache the compact
    // eight-byte tags once, before any textures are expanded.
    int tag = ((u32)s->layout->tilesets[1] - ROM_gTileset_General) >> 3;
    s->secondary = tag;
    s->room = s->inside && ((u32)s->layout->tilesets[0] == ROM_gTileset_Building || tag == 96);
    s->grove = tag == 102 || tag == 174 ? 1 : tag == 24 && (s->where & 255) == 1 ? 2 : 0;
    s->col = s->next = 0;
    SHOT->rayKey = 0;
    // Publish the arrival heading before the first render. The first
    // x comparison forces both axes to be set before either y check.
    s->angle = look;
    s->x = -400;  // outside the camera's fixed-point coordinate grid
    s->choice = 0;
    s->dirty = 0;
    s->centerX = -400;  // outside the padded map
    fill32(s->id, 0, sizeof s->id + sizeof s->reservedIds + sizeof s->slot);
    // The first grid reset also clears all reverse row references.
    fill32(SHOT->staged, 0, sizeof SHOT->staged);
    copy32(SHOT->code, hot_paint, sizeof SHOT->code);
    panorama();
    if (outside)
        scenery();
    buildings();
    gate_art();
    if (room() && center_room())
        for (int x = 0; x < 16; x++)
            FORMS[61 * 16 + x] = 31 - 3 * (x >> 1);
    for (int i = 1; i < INV_N; i++)
        s->inv[i] = divide(FOCAL * 256, i);
}
/* The live NPC and player sprites use the game's current OBJ tiles and
 * palette. Only our own copy of OAM is projected. */
static void people(void) {
    const struct Camera3 *s = sc;
    u16 *out = SHOT->oam;
    for (int k = 0; k < 128; k++)
        out[4 * k] = 0x200;
    // The moored ship is a single 128x64 field sprite built from four
    // 64x32 pieces. Use the game's own tiles only while it is present.
    if (s->gate == 3 && s->dy == 1024) {
        const u16 *boat = (const u16 *)(RAM_gSprites + 68);
        if (boat[20] == 0xe0c0 && (boat[31] & 5) == 1) {
            // The last walkable square is y=14. Keep affine scale
            // within the 2x hardware limit even as the warp starts.
            int scale = 512 - (s->y >> 10);
            int shift = divide(8192, scale);
            int left = 0xc038 - shift + (s->x >> 10) - 632;
            int top = 0x42fc + shift;
            for (int i = 0; i < 4; i++) {
                out[4*i] = top + (i >> 1) * shift;
                out[4*i+1] = left + (i & 1) * shift * 2;
                out[4*i+2] = boat[2] + i * 32;
            }
            out[3] = out[15] = scale;
            out[7] = out[11] = 0;
            return;
        }
    }
    int x, y;
    camera_at(&x, &y);
    // LeafGreen keeps the sprite centers in unwrapped field pixels. Their
    // differences retain sub-tile movement even as the field scrolls.
    unsigned player = MEM8(RAM_gPlayerAvatar_4);
    if (player >= 64)
        return;
    const s16 *pl = (const s16 *)(RAM_gSprites + 68 * player);
    int ax = x - (s->x >> 10) - pl[16];
    int ay = y - (s->y >> 10) - pl[17] + ((const s8 *)pl)[41];
    u16 order[16];
    int count = 0;
    for (int j = 0; j < 16; j++) {
        u32 obj = RAM_gObjectEvents + 36 * j;
        if (!(MEM8(obj) & 1) || j == MEM8(RAM_gPlayerAvatar_5))
            continue;
        int id = MEM8(obj + 4);
        if (id >= 64)
            continue;
        const u16 *sp = (const u16 *)(RAM_gSprites + 68 * id);
        if (((const u8 *)sp)[62] & 4)
            continue;
        int w = -(s8)((const u8 *)sp)[40], h = -(s8)((const u8 *)sp)[41];
        if ((unsigned)(w - 1) >= 32 || (unsigned)(h - 1) >= 32)
            continue;
        int east = (s16)(ax + sp[16]);
        int south = (s16)(ay + sp[17] + h);
        int z = (east * s->dx + south * s->dy) >> 10;
        if (z < 5 || z > 282)
            continue;
        int a = (south * s->dx - east * s->dy) >> 10;
        const int focal = 2 * FOCAL;
        int sx = CX + divide(a * focal, z);
        if (sx < 0 || sx >= 240)
            continue;
        int col = divide(sx * s->step, 240);
        if (z > SHOT->depth[col] + (s->inside ? 8 : 6))
            continue;
        // Preserve position and depth testing. Limit magnification inside
        // the last two tiles to keep the head in the 128-pixel OBJ box.
        // Keep actors behind the game's text layer and ahead of the scene.
        int sizeZ = z < 28 ? 28 : z;
        int scale = divide(sizeZ * 256 + FOCAL, focal);
        // The harbor ferry is an overhead 64x64 sprite. Scale its
        // footprint and keep its keel at the same depth as the water.
        if (s->gate == 5 && MEM8(obj + 5) == 108)
            scale *= 2;
        int sole = h == 16 ? 14 : h;
        int feet = CY + divide((EYE_HEIGHT + (s16)sp[19]) * focal + sizeZ / 2, sizeZ);
        int sy = feet - divide(sole * 256 + scale / 2, scale);
        if (sy < -63 || sy >= 224)
            continue;
        // OAM order resolves ties. Preserve interleaved matrix words.
        int k = count++;
        while (k && order[k - 1] > z) {
            order[k] = order[k - 1];
            typedef u32 Pair __attribute__((may_alias));
            ((Pair *)out)[2 * k] = ((Pair *)out)[2 * k - 2];
            out[4 * k + 2] = out[4 * k - 2];
            k--;
        }
        order[k] = z;
        u16 *o = out + 4 * k;
        o[0] = (sp[0] & 0xfc00) | 0x300 | ((sy - 2 * h) & 255);
        o[1] = (sp[1] & 0xc000) | (j << 9) | ((sx - 2 * w) & 511);
        o[2] = (sp[2] & ~0xc00) | 0x400;
        u16 *m = out + j * 16;
        m[3] = (sp[1] & 0x1000) ? -scale : scale;
        m[7] = m[11] = 0;
        m[15] = scale;
        if (scale < 128) {
            // Fallback contact point in case no wider OBJ canvas is free.
            // Standard walking animation groups have four directions.
            // For a subject facing the camera use their front-facing pose.
            static const u8 toward[] = {2, 1, 3, 0};
            u32 source = 0x06010000 + 32 * (sp[2] & 1023);
            if (sp[20] == 0xf0f8 && *(const u32 *)(sp + 4) == ROM_sAnimTable_Standard &&
                (((const u8 *)sp)[42] & 3) == toward[s->angle >> 14]) {
                // Match the alternating feet of the retail walk cycle.
                static const u8 front[] = {3, 0, 4, 0};
                int pose = ((const u8 *)sp)[42] < 4 ? 0 : front[((const u8 *)sp)[43] & 3];
                source = MEM32(*(const u32 *)(sp + 6) + 8 * pose);
                m[3] = scale;
            }
            SHOT->face[j] = source;
            SHOT->fallback[j] = feet - 2 * sole;
            SHOT->wide[j] = w;
            SHOT->tall[j] = h;
        }
    }
}
static __attribute__((noinline)) int choices(int stage);
static void prepare_view(void) {
    // Fly installs this callback after takeoff, before loading the destination.
    // Set both angles while the map is dark so the first visible view faces south.
    u32 callback = MEM32(RAM_gFieldCallback);
    if (callback == ROM_FieldCallback_FlyIntoMap_THUMB)
        look = desired = 1u << 14;
    // Both kinds of stairs can reverse direction between floors. Ordinary
    // directional exits use the same callback as non-moving stairs.
    if (callback == ROM_FieldCB_DefaultWarpExit_THUMB || callback == ROM_FieldCB_EscalatorWarpIn_THUMB)
        alignOnArrival = 1;
    if (waitForUnlock || !field() || (REG_DMA0CNT_H & 0x8000))
        return;
    if (!sc || sc->layout != WORLD->layout || sc->where != *MAPID) {
        view_init();
        return;
    }
    struct Camera3 *s = sc;
    int locked = LOCKED;
    if (locked) {
        choices(1);
        // A field script can edit either half of a distant barrier.
        s->dirty = 1;
    }
    if (s->col == 0) {
        camera_at(&s->realX, &s->realY);
        int nx = s->realX * FAC, ny = s->realY * FAC;
        int moving = nx != s->x || ny != s->y || look != s->angle;
        if (!locked && s->dirty) {
            s->dirty = 0;
            s->centerX = -400;
            moving = 1;
        }
        if (!moving && s->shown == 120 && visible) {
            // Static ground stays resident. Keep live objects and controls
            // updating without re-uploading the same image every few frames.
            people();
            return;
        }
        s->step = moving ? 80 : 120;
        SHOT->buildingKey = (s->step << 16) | look;
        s->x = nx;
        s->y = ny;
        // Icefall entrance water depends on the camera row (293). On
        // 1F (294) footsteps can crack live ice without locking input.
        // Refresh on row changes and for the final stationary projection.
        if (abs_i((s->x >> 14) - s->centerX) > 5 || abs_i((s->y >> 14) - s->centerY) > 5 ||
            ((unsigned)(WORLD->layoutId - 293) < 2 && (!moving || s->centerY != (ny >> 14)))) {
            s->centerX = s->x >> 14;
            s->centerY = s->y >> 14;
            fill32(s->grid, 0, sizeof s->grid);
            fill32(SHOT->usedRows, 0, sizeof SHOT->usedRows);
        }
        s->angle = look;
        s->dx = sin14(look + 16384) >> 4;
        s->dy = sin14(look) >> 4;
        s->eye = EYE_HEIGHT;
        s->horizon = CY / 2;
    }
    do {
        column(s->col++);
        if (s->col == s->step) {
            s->col = 0;
            SHOT->rayKey = SHOT->buildingKey;
            people();
            complete = 1;
            break;
        }
    } while (REG_VCOUNT < 145 || REG_VCOUNT >= 160);
}
/* Double-size OBJ normally clips anything enlarged beyond 2x. Center the
 * live tiles in a transparent 64x64 OBJ so hardware can scale close subjects.
 * Consult the game's current tile usage after every field VBlank. No game
 * slots are reserved. Only touch free tile runs, never the source sprites. */
static void closeups(void) {
    struct Shot *cam = SHOT;
    int freeEnd = 1024;
    int kept = 0;
    for (int i = 0; i < 16; i++) {
        const u16 *o = cam->oam + 4 * i;
        if ((o[0] & 0x300) != 0x300)
            break;
        int j = (o[1] >> 9) & 31;
        if (cam->oam[j * 16 + 15] >= 128) {
            cam->staged[i] = 0;
            continue;
        }
        int w = cam->wide[j], h = cam->tall[j];
        // people() already checked both upper bounds before staging.
        if (w < 8 || h < 8)
            continue;
        volatile u16 *dst = OAM + 4 * i;
        int start = o[2] & 1023;
        int slot = 0;
        while (freeEnd >= 64) {
            freeEnd -= 64;
            if (freeEnd < MEM16(RAM_gReservedSpriteTileCount))
                break;
            u32 a = RAM_gSpriteTileAllocBitmap + (freeEnd >> 3);
            if (!(MEM32(a) | MEM32(a + 4)) && freeEnd >= 64) {
                slot = freeEnd;
                break;
            }
        }
        int late = REG_VCOUNT < 160 || REG_VCOUNT > 220;
        u32 key = slot | (start << 10) | (j << 20) | ((u32)(w >> 3) << 24) | ((u32)(h >> 3) << 27);
        // The native VBlank can finish late. Keep a matching preview for
        // that frame only if the exact same slot is still free.
        if (!slot || (late && cam->staged[i] != key) || start + w * h / 16 > 1024) {
            cam->staged[i] = 0;
            int x = (s16)cam->oam[16 * j + 3];
            OAM[16 * j + 3] = x < 0 ? -128 : 128;
            OAM[16 * j + 15] = 128;
            dst[0] = (o[0] & 0xff00) | ((cam->fallback[j] - 2 * h) & 255);
            continue;
        }
        kept = i + 1;
        if (!late) {
            cam->staged[i] = key;
            u32 dest = 0x06010000 + 32 * slot;
            volatile u32 clear = 0;
            IO32(0xd4) = (u32)&clear;
            IO32(0xd8) = dest;
            IO32(0xdc) = 0x85000200;
            dest += (4 - h / 8) * 256 + (4 - w / 8) * 32;
            for (int r = 0; r < h / 4; r++) {
                IO32(0xd4) = cam->face[j] + r * w * 8;
                IO32(0xd8) = dest + 256 * r;
                IO32(0xdc) = 0x84000000 | (2 * w);
            }
        }
        dst[0] = 0x300 | ((o[0] + 2 * h - 64) & 255);
        dst[1] = 0xc000 | (j << 9) | ((o[1] + 2 * w - 64) & 511);
        dst[2] = (o[2] & 0xfc00) | slot;
    }
    for (int i = kept; i < 16; i++)
        cam->staged[i] = 0;
}
/* BG0 tiles 0x38..0x163 share VRAM with the projected field. Message text,
 * frames and route names lie outside that interval. For a script choice
 * mirror the game's current glyphs (including the cursor) above the frame
 * graphics. Only adjust display copies. The window buffers, text printer,
 * BG0 software tilemap and input stay entirely under LeafGreen's control. */
struct Window {
    u8 bg, x, y, w, h, pal;
    u16 base;
    const u32 *pixels;
};
static __attribute__((noinline, minsize)) int choices(int stage) {
    int next = 0x228;
    const struct Window *w = (const struct Window *)RAM_gWindows;
    for (int i = 0; i < 32; i++, w++) {
        if (w->bg)
            continue;
        int b = w->base, n = w->w * w->h;
        if (b >= 0x164 || b + n <= 0x38)
            continue;
        // Leave the upper portion of the Start list in its own tiles.
        // Only its first 39 collide. The affine map occupies 0x2c0..0x2c7.
        int dest = next;
        if (b == 0x13d) {
            dest = 0x2c8;
            if (n > 39)
                n = 39;
        } else {
            next += n;
            if (next > 0x2c0 || b + n > 0x164)
                return 0;
        }
        if (!w->pixels)
            return 0;
        if (stage) {
            fast_copy((void *)(0x06008000 + 32 * dest), w->pixels, 32 * n);
            continue;
        }
        // Repair the character data before remapping the visible text.
        // A cancelled save clears its Yes/No tiles as Start is rebuilt.
        int start = b == 0x13d ? 0x125 : b < 0x38 ? 0x38 : b;
        if (!complete && !sc->col)
            fast_copy((void *)(0x06008000 + 32 * start), SHOT->pixels + 8 * (start - 0x38),
                      32 * (b + n - start));
        volatile u16 *row = (volatile u16 *)BG0_MAP + w->y * 32 + w->x;
        if ((*row & 1023) == b) {
            int left = n, t = dest + (w->pal << 12);
            do {
                for (int x = 0; x < w->w && left; x++, left--)
                    row[x] = t++;
                row += 32;
            } while (left);
        }
    }
    if (stage)
        return 1;
    // The game clears a freed window's character data one last time.
    // Recommit the finished scene when the last overlapping window closes.
    if (sc->choice && next == 0x228 && !sc->col)
        complete = 1;
    sc->choice = next != 0x228;
    return 1;
}
static inline __attribute__((always_inline)) void display_view(void) {
    struct Shot *cam = SHOT;
    // prepare_view has already synchronized connected layouts.
    if (!field() || !wanted || (REG_DMA0CNT_H & 0x8000)) {
        exit_view();
        return;
    }
    if (!visible && !complete)
        return;
    if (!visible) {
        for (int i = 0; i < 15; i++)
            for (int j = 0; j < 10; j += 2) {
                int tile = 28 + i * 10 + j;
                MEM16(VIEW_MAP + 16 * i + j) = tile + ((tile + 1) << 8);
            }
        visible = 1;
    }
    // BG2X and BG2Y restart the scanline accumulator immediately on write.
    // Never rewrite them after the visible scan begins. Hardware reloads
    // the origin itself each frame. Set the scale before any bulk uploads.
    IO32(0x20) = 0x00800000;
    IO32(0x24) = (complete ? sc->step : sc->shown) == 80 ? 85 : 128;
    if ((unsigned)REG_VCOUNT - 160u < 66u)
        IO32(0x28) = IO32(0x2c) = 0;
    IO(0x50) = 0;
    REG_BG2CNT = 0x1b8b;
    REG_DISPCNT = 0x1541; // Mode 1: native BG0 text, affine BG2 scene, projected OBJ
    for (int i = 1; i < 12; i++)
        BG_PAL[i * 16] = cam->sky[i];
    // Repair tiles shared with Start before the first visible scanline.
    // Keep the small OBJ updates ahead of the bulk scene upload too.
    if ((LOCKED || sc->choice) && !choices(0)) {
        waitForUnlock = 1;
        exit_view();
        return;
    }
    fast_copy((void *)OAM, cam->oam, 1024);
    closeups();
    if (complete) {
        IO32(0xd4) = (u32)cam->pixels;
        IO32(0xd8) = GROUND_TILES;
        IO32(0xdc) = 0x84000000 | (sc->step * 20);
        sc->shown = sc->step;
        complete = 0;
    }
}
