/* mGBA only. Build a fresh party for an offline test in the grass on Route 1.
 * Never linked to the sender. No save image is needed. */
typedef unsigned int u32;
#define CALL(a) ((void (*)(void))((a)+1))()
void setup(void) {
    ((void(*)(int))0x0804c06d)(0);
    CALL(0x08054a3c);
    CALL(0x080d9738);
    *(unsigned short*)(*(u32*)0x03005008+0x3a4c)=0xffbc;
    *(unsigned short*)*(u32*)0x0300500c=0xffbb;
    CALL(0x08054a74);
    CALL(0x0805484c);
    ((void(*)(u32,int,int,int,int,int,int,int))0x0803da69)(0x02024284,7,9,20,1,1,0,0);
    *(unsigned char*)0x02024029=1;
    void (*give)(int,int)=(void*)0x0809a06d;
    give(4,20); give(1,5); give(13,5);
    void (*flag)(int)=(void*)0x0806e695;
    flag(0x828); flag(0x829); flag(0x82f);
#ifdef STORY_COMPLETE
    /* Simulate having completed four introductory scenes. Test copy only. */
    void (*scene)(int,int)=(void*)0x0806e599;
    scene(0x4076,5); scene(0x4079,4); scene(0x4083,1); scene(0x4089,1);
#endif
    const unsigned char *spawn=(const unsigned char*)0x08efffe0;
    ((void(*)(int,int,int,int,int))0x080553a1)(spawn[0],spawn[1],-1,spawn[2],spawn[3]);
    CALL(0x0805538c);
#ifdef LIT_CAVE
    flag(0x806); // FLAG_SYS_FLASH_ACTIVE on this temporary Rock Tunnel visit
#endif
    ((void(*)(int))0x08000559)(0x08056731);
}
