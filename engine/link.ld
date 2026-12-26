ENTRY(boot)
SECTIONS {
  .startup 0x0201d680 : { *(.startup) . = ALIGN(4); }
  ASSERT(SIZEOF(.startup) <= 0x180, "cold setup too large")
  .core 0x0203b174 : {
    KEEP(*(.entry))
    *(.live) *(.text*) *(.data*)
    . = ALIGN(4);
  }
  .state (NOLOAD) : { __bss_start = .; *(.bss*) *(COMMON) .  = ALIGN(4); __bss_end = .; }
  ASSERT(. <= 0x0203f174, "outside help tile reserve")
  /* Immutable placement and palette records. Help's disabled list and unused newlib
     reentrancy storage. Keep all live game fields and _impure_ptr clear. */
  .sites_a 0x0203f190 : { *(.sites_a) }
  ASSERT(. <= 0x0203f34c, "first placement bank overflow")
  .sites_b 0x0203f468 : { *(.sites_b) }
  ASSERT(. <= 0x0203f754, "second placement bank overflow")
  /* The retail games allocate from their own heap. The unused newlib
     allocator globals (f76c..fbaf) and the tail above them hold immutable
     data. Keep routines above the end of the allocator. */
  .tables 0x0203f76c : {
    *(.rodata*) . = ALIGN(4);
    __end_constants = .;
    . = MAX(., 0x0203fbb0);
    *(.tables*) . = ALIGN(4);
  }
  ASSERT(. <= 0x02040000, "static tables exceed EWRAM")
  .aux 0x03003700 : { *(.adapter) *(.ray) . = ALIGN(4); }
  ASSERT(SIZEOF(.aux) <= 0x678,"loop size")
  /DISCARD/ : { *(.ARM.*) *(.comment) *(.note*) }
}
