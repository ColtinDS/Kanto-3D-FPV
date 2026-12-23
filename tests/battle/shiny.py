"""Check the retail shiny predicate for every 16-bit value on a local ROM."""

import hashlib
import os
from pathlib import Path

import target
from unicorn import UC_ARCH_ARM, UC_MODE_THUMB, Uc
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_SP

rom = Path(os.environ["FRLG_ROM"]).read_bytes()
assert hashlib.sha1(rom).hexdigest() == target.ROM_SHA1
cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
cpu.mem_map(0x08044000, 4096)
cpu.mem_write(0x08044000, rom[0x44000:0x45000])
cpu.mem_map(0x03007000, 4096)
cpu.reg_write(UC_ARM_REG_SP, 0x03007F00)
tid = 0x46822431
high = 0x3260
count = 0
for value in range(65536):
    pid = (high << 16) | (value ^ (tid >> 16) ^ (tid & 65535) ^ high)
    cpu.reg_write(UC_ARM_REG_R0, tid)
    cpu.reg_write(UC_ARM_REG_R1, pid)
    cpu.reg_write(UC_ARM_REG_LR, 0x08044FF1)
    cpu.emu_start(target.ROM_IsShinyOtIdPersonality_THUMB, 0x08044FF0, count=24)
    shiny = cpu.reg_read(UC_ARM_REG_R0)
    assert shiny == int(value < 8), (value, shiny)
    count += shiny
print(
    "Retail shiny check:",
    count,
    "of 65536. Tested a fixed Trainer ID and all low halves of a personality value.",
)
