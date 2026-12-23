ENTRY(receive)
SECTIONS {
    .text 0x0201c400 : { *(.entry) *(.text*) *(.rodata*) . = ALIGN(4); }
    /DISCARD/ : { *(.ARM.*) *(.comment) *(.note*) }
    ASSERT(SIZEOF(.text)<=960, "loader too large")
}
