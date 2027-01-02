"""Exercise the linked Thumb routine on both streams and each map bank."""
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB
from unicorn.arm_const import (UC_ARM_REG_LR, UC_ARM_REG_SP, UC_ARM_REG_PC,
                                UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3)
from tools.surfaces import read_groups


def check(path):
    names = (path/"surfaces.h").read_text().splitlines()[0].split("{ ")[1].split(" }")[0].split(", ")
    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    cpu.mem_map(0x2000000,0x40000)
    with (path/"engine.elf").open("rb") as f:
        elf = ELFFile(f)
        symbols = {}
        for name in ("unpack_surfaces","indoor","outdoor","codes"):
            symbol, = elf.get_section_by_name(".symtab").get_symbol_by_name(name)
            sec = elf.get_section(symbol["st_shndx"])
            start = symbol["st_value"] & ~1
            offset = start - sec["sh_addr"]
            symbols[name] = symbol["st_value"]
            cpu.mem_write(start,sec.data()[offset:offset+symbol["st_size"]])
    stop = 0x2008000
    dest = 0x2001000
    for stream, groups in [("indoor",read_groups("rooms.def",names)), ("outdoor",read_groups("terrain.def",None))]:
        for index in range(65):
            expected = bytearray(groups[0])
            if index in groups:
                for j, v in enumerate(groups[index]):
                    if v:
                        expected[j] = v
            cpu.mem_write(dest-32,b"\xad"*1088)
            for reg, val in [(UC_ARM_REG_SP,stop),(UC_ARM_REG_LR,stop|1),(UC_ARM_REG_R0,dest),
                             (UC_ARM_REG_R1,symbols[stream]),(UC_ARM_REG_R2,index*3),(UC_ARM_REG_R3,symbols["codes"])]:
                cpu.reg_write(reg,val)
            cpu.emu_start(symbols["unpack_surfaces"],stop,count=100000)
            assert cpu.reg_read(UC_ARM_REG_SP)==stop and cpu.reg_read(UC_ARM_REG_PC)==stop
            assert cpu.mem_read(dest-32,1088)==b"\xad"*32+expected+b"\xad"*32, (stream,index)
    print("PASS",path.name,"130 guarded decoder comparisons")


if __name__ == "__main__":
    check(Path.cwd())
