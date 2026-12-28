"""GBA BIOS operations used by the isolated map renderer tests."""
from unicorn.arm_const import UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3


def bios(uc, interrupt, user):
    # scenery() divides small nonnegative offsets via the GBA BIOS.
    op = uc.mem_read(uc.reg_read(UC_ARM_REG_PC) - 2, 2)
    if op == b"\x0c\xdf":  # CpuFastSet, copy mode only
        src, dst = uc.reg_read(UC_ARM_REG_R0), uc.reg_read(UC_ARM_REG_R1)
        count = uc.reg_read(UC_ARM_REG_R2)
        assert 0 < count < 1 << 21 and count % 8 == src % 4 == dst % 4 == 0
        uc.mem_write(dst, bytes(uc.mem_read(src, count * 4)))
        return
    assert op == b"\x06\xdf"
    q, r = divmod(uc.reg_read(UC_ARM_REG_R0), uc.reg_read(UC_ARM_REG_R1))
    uc.reg_write(UC_ARM_REG_R0, q)
    uc.reg_write(UC_ARM_REG_R1, r)
    uc.reg_write(UC_ARM_REG_R3, q)
