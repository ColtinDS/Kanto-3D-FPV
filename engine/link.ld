ENTRY(boot)
SECTIONS {
  .core 0x0203b174 : {
    KEEP(*(.entry))
    *(.live) *(.text*) *(.data*)
    . = ALIGN(4);
  }
  .state (NOLOAD) : { __bss_start = .; *(.bss*) *(COMMON) .  = ALIGN(4); __bss_end = .; }
  ASSERT(. <= 0x0203f174, "outside help tile reserve")
  /* All four English maps end static EWRAM at 0203fbb0. Keep this
     region for constants and read-only routines, separate from every field and save buffer. */
  .tables 0x0203fbb0 : { *(.rodata*) *(.tables*) . = ALIGN(4); }
  ASSERT(SIZEOF(.tables) <= 0x450, "static tables exceed EWRAM")
  .aux 0x03003700 : { *(.adapter) *(.ray) . = ALIGN(4); }
  ASSERT(SIZEOF(.aux) <= 0x678,"loop size")
  /DISCARD/ : { *(.ARM.*) *(.comment) *(.note*) }
}
